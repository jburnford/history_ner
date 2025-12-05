#!/usr/bin/env python3
"""
NER extraction using OpenAI API directly.
"""

import json
import argparse
import os
import time
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """You are an expert Named Entity Recognition system. Extract all named entities from the provided text and categorize them according to the OntoNotes 5.0 schema.

Entity Types to Extract:
- PERSON: Names of people (e.g., "William Shakespeare", "King George III")
- ORGANIZATION: Companies, institutions, agencies (e.g., "East India Company", "Parliament")
- GPE: Geopolitical entities - countries, cities, states (e.g., "London", "France", "Virginia")
- LOCATION: Non-GPE locations - mountains, rivers, regions (e.g., "Atlantic Ocean", "Alps")
- DATE: Dates and periods (e.g., "1776", "the 18th century", "March")
- MONEY: Monetary values (e.g., "five pounds", "£100")
- NORP: Nationalities, religious, political groups (e.g., "British", "Catholics", "Whigs")
- EVENT: Named events (e.g., "the Reformation", "Boston Tea Party")
- WORK_OF_ART: Titles of books, songs, etc. (e.g., "Paradise Lost", "Magna Carta")
- LAW: Named laws, treaties (e.g., "Navigation Acts", "Treaty of Utrecht")
- PRODUCT: Named products, vehicles (e.g., "HMS Victory")
- SHIP: Names of ships (e.g., "Mayflower", "Golden Hind")
- LANGUAGE: Named languages (e.g., "Latin", "French")

Examples:
Input: "In 1603, Tokugawa Ieyasu established the Tokugawa shogunate in Edo, which would later become Tokyo."
Output: {"PERSON": ["Tokugawa Ieyasu"], "ORGANIZATION": ["Tokugawa shogunate"], "GPE": ["Edo", "Tokyo"], "LOCATION": [], "DATE": ["1603"], "MONEY": [], "NORP": [], "EVENT": [], "WORK_OF_ART": [], "LAW": [], "PRODUCT": [], "SHIP": [], "LANGUAGE": []}

Input: "The Tale of Genji, written by Murasaki Shikibu during the Heian period, is considered one of the world's first novels."
Output: {"PERSON": ["Murasaki Shikibu"], "ORGANIZATION": [], "GPE": [], "LOCATION": [], "DATE": ["Heian period"], "MONEY": [], "NORP": [], "EVENT": [], "WORK_OF_ART": ["Tale of Genji"], "LAW": [], "PRODUCT": [], "SHIP": [], "LANGUAGE": []}

Input: "During the Meiji Restoration, Japan rapidly modernized under Emperor Meiji, adopting Western technologies and institutions."
Output: {"PERSON": ["Emperor Meiji"], "ORGANIZATION": [], "GPE": ["Japan"], "LOCATION": [], "DATE": [], "MONEY": [], "NORP": ["Western"], "EVENT": ["Meiji Restoration"], "WORK_OF_ART": [], "LAW": [], "PRODUCT": [], "SHIP": [], "LANGUAGE": []}

IMPORTANT:
- Return ONLY valid JSON with the exact structure shown above
- Include ALL 13 entity type keys, using empty lists [] for types with no entities
- Extract entities exactly as they appear in the text
- Do not include any explanation or text outside the JSON object"""

def extract_entities(client, text: str, model: str) -> dict:
    """Extract entities from text using OpenAI API."""
    try:
        # GPT-5.x uses max_completion_tokens instead of max_tokens
        if model.startswith("gpt-5"):
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Extract all named entities from this text:\n\n{text}"}
                ],
                temperature=0.0,
                max_completion_tokens=2000
            )
        else:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Extract all named entities from this text:\n\n{text}"}
                ],
                temperature=0.0,
                max_tokens=2000
            )

        result_text = response.choices[0].message.content.strip()

        # Try to extract JSON from response
        if result_text.startswith("```"):
            lines = result_text.split("\n")
            json_lines = []
            in_json = False
            for line in lines:
                if line.startswith("```json"):
                    in_json = True
                    continue
                elif line.startswith("```"):
                    in_json = False
                    continue
                elif in_json:
                    json_lines.append(line)
            result_text = "\n".join(json_lines)

        return json.loads(result_text)

    except json.JSONDecodeError as e:
        return {"error": f"JSON parse error: {e}", "raw": result_text[:500]}
    except Exception as e:
        return {"error": str(e)}

def main():
    parser = argparse.ArgumentParser(description="NER extraction using OpenAI API")
    parser.add_argument("--input", required=True, help="Input JSONL file")
    parser.add_argument("--output", required=True, help="Output JSONL file")
    parser.add_argument("--model", default="gpt-4.1", help="Model name (default: gpt-4.1)")
    parser.add_argument("--limit", type=int, help="Limit number of samples")
    parser.add_argument("--delay", type=float, default=0.2, help="Delay between requests (seconds)")
    args = parser.parse_args()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY not found in environment or .env file")
        return

    client = OpenAI(api_key=api_key)

    # Load existing results to resume
    existing_ids = set()
    output_path = Path(args.output)
    if output_path.exists():
        with open(output_path) as f:
            for line in f:
                if line.strip():
                    existing_ids.add(json.loads(line)["id"])
        print(f"Resuming from {len(existing_ids)} existing results")

    # Load input samples
    samples = []
    with open(args.input) as f:
        for line in f:
            if line.strip():
                samples.append(json.loads(line))

    if args.limit:
        samples = samples[:args.limit]

    print(f"Processing {len(samples)} samples with model {args.model}")

    processed = 0
    errors = 0

    with open(args.output, "a") as out_f:
        for i, sample in enumerate(samples):
            if sample["id"] in existing_ids:
                continue

            entities = extract_entities(client, sample["text"], args.model)

            result = {
                "id": sample["id"],
                "text": sample["text"][:200] + "..." if len(sample["text"]) > 200 else sample["text"],
                "full_text_len": len(sample["text"]),
                "model": args.model,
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
    print(f"Results saved to {args.output}")

if __name__ == "__main__":
    main()
