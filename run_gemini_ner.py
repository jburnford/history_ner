#!/usr/bin/env python3
"""Run NER using Google AI Studio API (Gemini)."""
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
    import google.generativeai as genai
except ImportError:
    print("Installing google-generativeai...")
    import subprocess
    subprocess.run(["pip", "install", "google-generativeai"], check=True)
    import google.generativeai as genai


def extract_entities(model, text):
    """Extract named entities using Gemini."""

    prompt = f"""You are a digital historian. We are creating a gold/silver standard for NER fine-tuning.

Extract all named entities from this early modern English text.
Return ONLY a JSON object with these entity types as keys:
- PERSON: names of people (e.g., "John Smith", "King Charles")
- LOCATION: places, cities, countries, geographic features (e.g., "London", "Virginia")
- ORGANIZATION: companies, institutions, groups (e.g., "East India Company", "Parliament")
- DATE: dates, years, time periods (e.g., "1642", "the 5th of November")
- WORK: titles of books, documents, laws, treaties, newspapers (e.g., "Paradise Lost", "Magna Carta")
- EVENT: historical events, battles, treaties (e.g., "Battle of Naseby", "Great Fire of London")
- SHIP: vessel names (e.g., "HMS Victory", "Mayflower")
- MONEY: monetary amounts, currencies (e.g., "ten shillings", "100 pounds sterling")
- PRODUCT: trade goods, commodities (e.g., "Virginia tobacco", "East India silk")

For each entity type, provide a list of the exact text spans found.
If no entities of a type are found, use an empty list.

Example output format:
{{
  "PERSON": ["John Smith", "King Charles"],
  "LOCATION": ["London", "Virginia"],
  "ORGANIZATION": ["East India Company"],
  "DATE": ["1642", "the 5th of November"],
  "WORK": ["Paradise Lost"],
  "EVENT": ["Battle of Naseby"],
  "SHIP": ["Mayflower"],
  "MONEY": ["ten shillings"],
  "PRODUCT": ["Virginia tobacco"]
}}

Text:
{text}

Return only valid JSON, no explanation:"""

    try:
        response = model.generate_content(prompt)
        result_text = response.text.strip()

        # Try to parse JSON from code blocks
        if result_text.startswith("```"):
            lines = result_text.split("\n")
            # Remove first and last lines (```json and ```)
            result_text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

        entities = json.loads(result_text)
        return entities
    except json.JSONDecodeError as e:
        print(f"JSON parse error: {e}")
        return {"PERSON": [], "LOCATION": [], "ORGANIZATION": [], "DATE": [], "WORK": [], "EVENT": [], "SHIP": [], "MONEY": [], "PRODUCT": [], "parse_error": str(e), "raw": result_text[:500]}
    except Exception as e:
        print(f"API error: {e}")
        return {"PERSON": [], "LOCATION": [], "ORGANIZATION": [], "DATE": [], "WORK": [], "EVENT": [], "SHIP": [], "MONEY": [], "PRODUCT": [], "error": str(e)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Input JSONL file")
    parser.add_argument("--output", required=True, help="Output JSONL file")
    parser.add_argument("--model", default="gemini-2.5-pro-preview-05-06",
                        help="Model (e.g., gemini-2.5-pro-preview-05-06, gemini-1.5-pro)")
    parser.add_argument("--limit", type=int, default=None, help="Limit samples")
    args = parser.parse_args()

    # Configure Google AI
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("Set GOOGLE_API_KEY environment variable")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(args.model)

    samples = []
    with open(args.input) as f:
        for line in f:
            samples.append(json.loads(line))

    if args.limit:
        samples = samples[:args.limit]

    print(f"Processing {len(samples)} samples with {args.model}...")

    # Check for existing progress
    output_path = Path(args.output)
    processed_ids = set()
    if output_path.exists():
        with open(output_path) as f:
            for line in f:
                processed_ids.add(json.loads(line)["id"])
        print(f"Resuming from {len(processed_ids)} already processed")

    with open(args.output, "a") as f:
        for i, sample in enumerate(samples):
            if sample["id"] in processed_ids:
                continue

            if i % 10 == 0:
                print(f"  {i}/{len(samples)}...")

            entities = extract_entities(model, sample["text"])

            result = {
                "id": sample["id"],
                "text": sample["text"][:200] + "..." if len(sample["text"]) > 200 else sample["text"],
                "full_text_len": len(sample["text"]),
                "model": args.model,
                "entities": entities
            }

            f.write(json.dumps(result) + "\n")
            f.flush()

            # Rate limiting (Gemini has generous limits but still good practice)
            time.sleep(0.5)

    print(f"Done! Saved to {args.output}")


if __name__ == "__main__":
    main()
