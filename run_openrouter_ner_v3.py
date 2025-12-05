#!/usr/bin/env python3
"""Run NER v3 using OpenRouter API with 14 entity types including COMMODITY for Atlantic world texts."""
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


def extract_entities(client, text, model="google/gemini-2.5-pro", max_retries=3):
    """Extract named entities using OpenRouter with v3 prompt (14 entity types with COMMODITY)."""

    prompt = f"""You are a digital historian specializing in the early modern Atlantic world (1500-1800).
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

Return valid JSON with all 14 keys. Use empty lists [] for types with no entities found.

Text to analyze:
{text}

Return only valid JSON, no explanation:"""

    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=model,
                max_tokens=16384,
                messages=[{"role": "user", "content": prompt}],
            )

            result_text = response.choices[0].message.content
            if result_text is None:
                result_text = ""
            result_text = result_text.strip()

            # Try to parse JSON from code blocks
            if result_text.startswith("```"):
                lines = result_text.split("\n")
                result_text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

            entities = json.loads(result_text)
            return entities

        except json.JSONDecodeError as e:
            print(f"JSON parse error: {e}")
            return {"error": f"JSON parse error: {e}", "raw": result_text[:500]}
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # exponential backoff: 1, 2, 4 seconds
                print(f"API error (attempt {attempt + 1}/{max_retries}): {e}. Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                print(f"API error after {max_retries} attempts: {e}")
                return {"error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="NER v3 with COMMODITY category via OpenRouter")
    parser.add_argument("--input", required=True, help="Input JSONL file")
    parser.add_argument("--output", required=True, help="Output JSONL file")
    parser.add_argument("--model", default="google/gemini-2.5-pro", help="Model name")
    parser.add_argument("--limit", type=int, default=None, help="Limit samples")
    parser.add_argument("--delay", type=float, default=0.5, help="Delay between requests")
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
            if line.strip():
                samples.append(json.loads(line))

    if args.limit:
        samples = samples[:args.limit]

    print(f"Processing {len(samples)} samples with {args.model} (v3 prompt with COMMODITY)")

    # Check for existing progress
    output_path = Path(args.output)
    processed_ids = set()
    if output_path.exists():
        with open(output_path) as f:
            for line in f:
                if line.strip():
                    processed_ids.add(json.loads(line)["id"])
        print(f"Resuming from {len(processed_ids)} already processed")

    processed = 0
    errors = 0

    with open(args.output, "a") as f:
        for i, sample in enumerate(samples):
            if sample["id"] in processed_ids:
                continue

            entities = extract_entities(client, sample["text"], args.model)

            result = {
                "id": sample["id"],
                "text": sample["text"][:200] + "..." if len(sample["text"]) > 200 else sample["text"],
                "full_text_len": len(sample["text"]),
                "model": args.model,
                "prompt_version": "v3",
                "entities": entities
            }

            f.write(json.dumps(result) + "\n")
            f.flush()

            processed += 1
            if "error" in entities:
                errors += 1

            if processed % 10 == 0:
                print(f"Processed {processed}/{len(samples) - len(processed_ids)} (errors: {errors})")

            time.sleep(args.delay)

    print(f"\nComplete! Processed {processed} samples, {errors} errors")
    print(f"Results saved to {args.output}")


if __name__ == "__main__":
    main()
