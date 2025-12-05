#!/usr/bin/env python3
"""Run NER using fine-tuned Qwen 72B on nibi."""
import json
import argparse
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

# Anachronistic examples for hallucination detection
ANACHRONISTIC_EXAMPLES = [
    "Tokyo", "Beijing", "Shanghai", "Kyoto", "Osaka", "Hiroshima",
    "Mount Fuji", "Great Wall of China", "Forbidden City", "Yangtze River",
    "Yamato", "Mikasa", "USS Enterprise", "Titanic",
    "Toyota", "Bank of Japan", "Hayao Miyazaki", "Mulan",
    "Meiji Restoration", "Russo-Japanese War", "Tale of Genji",
    "Treaty of Kanagawa", "Sakoku Edict", "sake", "katana", "rickshaw"
]

def build_prompt(text):
    """Build NER prompt matching OpenRouter version."""
    return f"""You are a digital historian. We are creating a gold/silver standard for NER fine-tuning.

Extract all named entities from this early modern English text.
Return ONLY a JSON object with these 13 entity types as keys (based on OntoNotes 5.0):

- PERSON: names of people, including fictional characters (e.g., "Hayao Miyazaki", "Mulan")
- ORGANIZATION: companies, agencies, institutions, groups (e.g., "Toyota", "Bank of Japan")
- GPE: geopolitical entities - countries, states, cities (e.g., "Tokyo", "Beijing", "Kyoto")
- LOCATION: non-GPE locations - mountains, seas, parks, regions (e.g., "Mount Fuji", "Yangtze River")
- DATE: absolute and relative dates or periods (e.g., "2024", "the Meiji era")
- MONEY: monetary values with currency (e.g., "500 yen", "100 yuan")
- NORP: nationalities, religious, or political groups (e.g., "Japanese", "Buddhist", "Confucian")
- EVENT: named historical events, wars, disasters (e.g., "Meiji Restoration", "Russo-Japanese War")
- WORK_OF_ART: titles of books, songs, artworks (e.g., "Tale of Genji", "Erta Ria")
- LAW: named laws, acts, treaties (e.g., "Treaty of Kanagawa", "Sakoku Edict")
- PRODUCT: manufactured goods, vehicles, food (e.g., "sake", "katana", "rickshaw")
- SHIP: vessel names (e.g., "Yamato", "Mikasa")
- LANGUAGE: names of languages (e.g., "Japanese", "Mandarin")

IMPORTANT: The examples above are just to show the FORMAT. Do NOT include them in your output unless they actually appear in the text. Only extract entities that are ACTUALLY PRESENT in the text below.

For each entity type, provide a list of the exact text spans found.
If no entities of a type are found, use an empty list.

Example output format:
{{
  "PERSON": ["Hayao Miyazaki"],
  "ORGANIZATION": ["Toyota"],
  "GPE": ["Tokyo", "Beijing"],
  "LOCATION": ["Mount Fuji"],
  "DATE": ["2024"],
  "MONEY": ["500 yen"],
  "NORP": ["Japanese"],
  "EVENT": ["Meiji Restoration"],
  "WORK_OF_ART": ["Tale of Genji"],
  "LAW": ["Treaty of Kanagawa"],
  "PRODUCT": ["sake"],
  "SHIP": ["Yamato"],
  "LANGUAGE": ["Japanese"]
}}

Text:
{text}

Return only valid JSON with entities ACTUALLY FOUND in the text above, no explanation:"""


def extract_entities(model, tokenizer, text, device):
    """Extract entities from text."""
    prompt = build_prompt(text)

    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=4096)
    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=1024,
            do_sample=False,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id,
        )

    # Decode only the new tokens
    response = tokenizer.decode(outputs[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True)
    response = response.strip()

    # Parse JSON
    try:
        # Handle code blocks
        if response.startswith("```"):
            lines = response.split("\n")
            response = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

        entities = json.loads(response)

        # Check for hallucinations
        hallucinations = []
        for etype, values in entities.items():
            if isinstance(values, list):
                for v in values:
                    if v in ANACHRONISTIC_EXAMPLES:
                        hallucinations.append(v)

        if hallucinations:
            entities["_hallucinations"] = hallucinations

        return entities
    except json.JSONDecodeError as e:
        return {
            "PERSON": [], "ORGANIZATION": [], "GPE": [], "LOCATION": [],
            "DATE": [], "MONEY": [], "NORP": [], "EVENT": [],
            "WORK_OF_ART": [], "LAW": [], "PRODUCT": [], "SHIP": [], "LANGUAGE": [],
            "parse_error": str(e), "raw": response[:500]
        }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Input JSONL file")
    parser.add_argument("--output", required=True, help="Output JSONL file")
    parser.add_argument("--base_model", default="Qwen/Qwen1.5-72B", help="Base model")
    parser.add_argument("--adapter_path", default="/scratch/jic823/qwen72b_qlora_output", help="LoRA adapter path")
    parser.add_argument("--limit", type=int, default=None, help="Limit samples")
    parser.add_argument("--use_adapter", action="store_true", help="Use LoRA adapter (pretrained model)")
    args = parser.parse_args()

    print(f"Loading tokenizer from {args.base_model}...")
    tokenizer = AutoTokenizer.from_pretrained(args.base_model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    print(f"Loading base model from {args.base_model}...")
    model = AutoModelForCausalLM.from_pretrained(
        args.base_model,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=True,
        load_in_4bit=True,
    )

    if args.use_adapter:
        print(f"Loading LoRA adapter from {args.adapter_path}...")
        model = PeftModel.from_pretrained(model, args.adapter_path)

    model.eval()
    device = next(model.parameters()).device
    print(f"Model loaded on {device}")

    # Load samples
    samples = []
    with open(args.input) as f:
        for line in f:
            samples.append(json.loads(line))

    if args.limit:
        samples = samples[:args.limit]

    print(f"Processing {len(samples)} samples...")

    # Check for existing progress
    output_path = Path(args.output)
    processed_ids = set()
    if output_path.exists():
        with open(output_path) as f:
            for line in f:
                processed_ids.add(json.loads(line)["id"])
        print(f"Resuming from {len(processed_ids)} already processed")

    hallucination_count = 0
    with open(args.output, "a") as f:
        for i, sample in enumerate(samples):
            if sample["id"] in processed_ids:
                continue

            if i % 10 == 0:
                print(f"  {i}/{len(samples)}...")

            entities = extract_entities(model, tokenizer, sample["text"], device)

            if "_hallucinations" in entities:
                hallucination_count += 1
                print(f"  HALLUCINATION DETECTED: {entities['_hallucinations']}")

            result = {
                "id": sample["id"],
                "text": sample["text"][:200] + "..." if len(sample["text"]) > 200 else sample["text"],
                "full_text_len": len(sample["text"]),
                "model": f"qwen72b-pretrained" if args.use_adapter else "qwen72b-base",
                "entities": entities
            }

            f.write(json.dumps(result) + "\n")
            f.flush()

    print(f"Done! Saved to {args.output}")
    print(f"Detected {hallucination_count} samples with anachronistic hallucinations")


if __name__ == "__main__":
    main()
