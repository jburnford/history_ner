#!/usr/bin/env python3
"""Run NER v3 with COMMODITY category for Atlantic world texts."""
import json
import os
import time
import argparse
from pathlib import Path

# Load .env file
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    with open(env_path) as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                key, value = line.strip().split("=", 1)
                os.environ[key] = value

import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

# Disable safety filters for historical text analysis
SAFETY_SETTINGS = {
    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
}

SYSTEM_PROMPT = """You are a digital historian specializing in the early modern Atlantic world (1500-1800).
Extract all named entities from this historical text.

Return ONLY a JSON object with these 14 entity types:

- PERSON: names of people (e.g., "King George III", "William Penn")
- ORGANIZATION: companies, institutions (e.g., "East India Company", "Hudson's Bay Company")
- GPE: countries, states, cities (e.g., "Virginia", "Barbados", "London")
- LOCATION: non-GPE locations - seas, rivers, regions (e.g., "Atlantic Ocean", "Caribbean")
- DATE: dates and periods (e.g., "1776", "the 18th century")
- MONEY: monetary values (e.g., "five pounds", "100 shillings")
- NORP: nationalities, religious, political groups (e.g., "British", "Quakers", "Whigs")
- EVENT: named events (e.g., "Boston Tea Party", "Glorious Revolution")
- WORK_OF_ART: titles of books, pamphlets (e.g., "Paradise Lost", "Common Sense")
- LAW: laws, treaties, acts (e.g., "Navigation Acts", "Treaty of Utrecht")
- COMMODITY: trade goods and raw materials (e.g., "sugar", "rum", "tobacco", "cotton", "molasses", "indigo", "rice", "furs")
- PRODUCT: manufactured goods (e.g., "musket", "cloth", "pottery")
- SHIP: vessel names (e.g., "Mayflower", "HMS Victory")
- LANGUAGE: languages (e.g., "Latin", "French")

IMPORTANT RULES:
1. Only extract entities ACTUALLY PRESENT in the text - do not copy from examples
2. Preserve original historical spelling exactly as written (e.g., "Barbadoes" not "Barbados", "Virginea" not "Virginia")
3. Do not normalize, modernize, or add modern equivalents
4. Extract the exact text spans as they appear in the source

Return valid JSON with all 14 keys. Use empty lists [] for types with no entities found."""

def extract_entities(model, text):
    """Extract entities using Gemini."""
    try:
        response = model.generate_content(
            f"{SYSTEM_PROMPT}\n\nText to analyze:\n{text}",
            generation_config=genai.types.GenerationConfig(
                temperature=0.0,
                max_output_tokens=2000,
            ),
            safety_settings=SAFETY_SETTINGS
        )
        
        result_text = response.text.strip()
        
        # Extract JSON from response
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0].strip()
        elif "```" in result_text:
            result_text = result_text.split("```")[1].split("```")[0].strip()
        
        return json.loads(result_text)
    
    except json.JSONDecodeError as e:
        return {"error": f"JSON parse error: {e}", "raw": result_text[:500]}
    except Exception as e:
        return {"error": str(e)}

def main():
    parser = argparse.ArgumentParser(description="NER v3 with COMMODITY category")
    parser.add_argument("--input", required=True, help="Input JSONL file")
    parser.add_argument("--output", required=True, help="Output JSONL file")
    parser.add_argument("--model", default="gemini-2.5-pro", help="Model name")
    parser.add_argument("--limit", type=int, help="Limit samples")
    parser.add_argument("--delay", type=float, default=0.3, help="Delay between requests")
    args = parser.parse_args()

    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GOOGLE_API_KEY not found")
        return

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(args.model)

    # Load existing results to resume
    existing_ids = set()
    output_path = Path(args.output)
    if output_path.exists():
        with open(output_path) as f:
            for line in f:
                if line.strip():
                    existing_ids.add(json.loads(line)["id"])
        print(f"Resuming from {len(existing_ids)} existing results")

    # Load samples
    samples = []
    with open(args.input) as f:
        for line in f:
            if line.strip():
                samples.append(json.loads(line))

    if args.limit:
        samples = samples[:args.limit]

    print(f"Processing {len(samples)} samples with {args.model} (v3 prompt with COMMODITY)")

    processed = 0
    errors = 0

    with open(args.output, "a") as out_f:
        for sample in samples:
            if sample["id"] in existing_ids:
                continue

            entities = extract_entities(model, sample["text"])

            result = {
                "id": sample["id"],
                "text": sample["text"][:200] + "..." if len(sample["text"]) > 200 else sample["text"],
                "full_text_len": len(sample["text"]),
                "model": args.model,
                "prompt_version": "v3",
                "entities": entities
            }

            out_f.write(json.dumps(result) + "\n")
            out_f.flush()

            processed += 1
            if "error" in entities:
                errors += 1

            if processed % 10 == 0:
                print(f"Processed {processed}/{len(samples) - len(existing_ids)} (errors: {errors})")

            time.sleep(args.delay)

    print(f"\nComplete! Processed {processed} samples, {errors} errors")

if __name__ == "__main__":
    main()
