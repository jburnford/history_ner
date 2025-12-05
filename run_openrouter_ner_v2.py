#!/usr/bin/env python3
"""Run NER using OpenRouter API with OntoNotes-based 13 entity types and anachronistic examples."""
import json
import os
import time
import argparse
from pathlib import Path

# Load .env file if it exists
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    with open(env_path) as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                key, value = line.strip().split("=", 1)
                os.environ[key] = value

try:
    import openai
except ImportError:
    print("Installing openai...")
    import subprocess
    subprocess.run(["pip", "install", "openai"], check=True)
    import openai

# Anachronistic examples - China/Japan locations and modern ships that won't appear in early modern English texts
ANACHRONISTIC_EXAMPLES = [
    # Locations
    "Tokyo", "Beijing", "Shanghai", "Kyoto", "Osaka", "Hiroshima",
    "Mount Fuji", "Great Wall of China", "Forbidden City", "Yangtze River",
    # Ships
    "Yamato", "Mikasa", "USS Enterprise", "Titanic",
    # Other
    "Toyota", "Bank of Japan", "Hayao Miyazaki", "Mulan",
    "Meiji Restoration", "Russo-Japanese War", "Tale of Genji",
    "Treaty of Kanagawa", "Sakoku Edict", "sake", "katana", "rickshaw"
]

def extract_entities(client, text, model="google/gemini-2.5-pro-preview"):
    """Extract named entities using OpenRouter with OntoNotes-based schema."""

    # Using anachronistic Chinese/Japanese examples that cannot appear in early modern English texts
    prompt = f"""You are a digital historian. We are creating a gold/silver standard for NER fine-tuning.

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

    try:
        # Check if this is a thinking model that needs special handling
        is_thinking_model = "think" in model.lower() or "olmo" in model.lower()

        extra_body = {}
        if is_thinking_model:
            extra_body["include_reasoning"] = True

        response = client.chat.completions.create(
            model=model,
            max_tokens=2048 if is_thinking_model else 1024,
            messages=[{"role": "user", "content": prompt}],
            extra_body=extra_body if extra_body else None
        )

        result_text = response.choices[0].message.content
        if result_text is None:
            result_text = ""
        result_text = result_text.strip()

        # Handle thinking model output - strip <think>...</think> tags
        if "<think>" in result_text and "</think>" in result_text:
            parts = result_text.split("</think>")
            if len(parts) > 1:
                result_text = parts[-1].strip()
            else:
                result_text = result_text.split("</think>")[0].split("<think>")[-1].strip()

        # Try to parse JSON from code blocks
        if result_text.startswith("```"):
            lines = result_text.split("\n")
            result_text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

        entities = json.loads(result_text)

        # Check for anachronistic hallucinations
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
        print(f"JSON parse error: {e}")
        return {"PERSON": [], "ORGANIZATION": [], "GPE": [], "LOCATION": [], "DATE": [], "MONEY": [], "NORP": [], "EVENT": [], "WORK_OF_ART": [], "LAW": [], "PRODUCT": [], "SHIP": [], "LANGUAGE": [], "parse_error": str(e), "raw": result_text[:500]}
    except Exception as e:
        print(f"API error: {e}")
        return {"PERSON": [], "ORGANIZATION": [], "GPE": [], "LOCATION": [], "DATE": [], "MONEY": [], "NORP": [], "EVENT": [], "WORK_OF_ART": [], "LAW": [], "PRODUCT": [], "SHIP": [], "LANGUAGE": [], "error": str(e)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Input JSONL file")
    parser.add_argument("--output", required=True, help="Output JSONL file")
    parser.add_argument("--model", default="google/gemini-2.5-pro-preview",
                        help="Model (e.g., google/gemini-2.5-pro-preview, allenai/olmo-2-0325-32b-instruct)")
    parser.add_argument("--limit", type=int, default=None, help="Limit samples")
    args = parser.parse_args()

    # OpenRouter uses OpenAI-compatible API
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("Set OPENROUTER_API_KEY environment variable")

    client = openai.OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    samples = []
    with open(args.input) as f:
        for line in f:
            samples.append(json.loads(line))

    if args.limit:
        samples = samples[:args.limit]

    print(f"Processing {len(samples)} samples with {args.model}...")
    print(f"Using 13 OntoNotes-based entity types")
    print(f"Using anachronistic China/Japan examples to detect hallucinations")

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

            entities = extract_entities(client, sample["text"], args.model)

            if "_hallucinations" in entities:
                hallucination_count += 1
                print(f"  HALLUCINATION DETECTED: {entities['_hallucinations']}")

            result = {
                "id": sample["id"],
                "text": sample["text"][:200] + "..." if len(sample["text"]) > 200 else sample["text"],
                "full_text_len": len(sample["text"]),
                "model": args.model,
                "entities": entities
            }

            f.write(json.dumps(result) + "\n")
            f.flush()

            # Rate limiting
            time.sleep(0.5)

    print(f"Done! Saved to {args.output}")
    print(f"Detected {hallucination_count} samples with anachronistic hallucinations")


if __name__ == "__main__":
    main()
