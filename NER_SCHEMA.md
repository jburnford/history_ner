# NER Schema v3: Atlantic World Historical Texts (1500-1800)

Named Entity Recognition schema designed for early modern Atlantic world texts, extending OntoNotes categories with domain-specific additions for historical trade and maritime content.

## Entity Types (14 categories)

### Standard OntoNotes Categories

| Type | Description | Examples |
|------|-------------|----------|
| **PERSON** | Names of individuals | "King George III", "William Penn", "Cotton Mather" |
| **ORGANIZATION** | Companies, institutions, governing bodies | "East India Company", "Hudson's Bay Company", "Royal Society" |
| **GPE** | Geo-Political Entities: countries, states, cities | "Virginia", "Barbados", "London", "Barbadoes" (historical spelling) |
| **LOCATION** | Non-GPE locations: seas, rivers, regions, geographic features | "Atlantic Ocean", "Caribbean", "Mississippi River" |
| **DATE** | Dates, periods, temporal expressions | "1776", "the 18th century", "M. DCC. XX." |
| **MONEY** | Monetary values and currencies | "five pounds", "100 shillings", "50 livres" |
| **NORP** | Nationalities, Religious groups, Political groups | "British", "Quakers", "Whigs", "French" |
| **EVENT** | Named historical events | "Boston Tea Party", "Glorious Revolution", "Treaty of Paris" |
| **WORK_OF_ART** | Titles of books, pamphlets, documents | "Paradise Lost", "Common Sense", "The Wealth of Nations" |
| **LAW** | Laws, treaties, acts, legal documents | "Navigation Acts", "Treaty of Utrecht", "Stamp Act" |
| **LANGUAGE** | Languages mentioned in text | "Latin", "French", "Spanish" |

### Domain-Specific Categories (Atlantic World)

| Type | Description | Examples |
|------|-------------|----------|
| **COMMODITY** | Trade goods and raw materials central to Atlantic commerce | "sugar", "rum", "tobacco", "cotton", "molasses", "indigo", "rice", "furs", "slaves" |
| **PRODUCT** | Manufactured or processed goods | "musket", "cloth", "pottery", "gunpowder" |
| **SHIP** | Named vessels | "Mayflower", "HMS Victory", "Santa Maria" |

## Extraction Rules

1. **Preserve Original Spelling**: Extract entities exactly as written in historical sources
   - Use "Barbadoes" not "Barbados"
   - Use "Virginea" not "Virginia"
   - Do not normalize or modernize spellings

2. **Extract Actual Text Spans**: Only extract entities present in the source text, not inferred or example entities

3. **Empty Categories**: Return empty lists `[]` for entity types with no instances in the text

4. **Disambiguation**: Some terms require context:
   - "Cotton" as PERSON (Cotton Mather) vs COMMODITY (the trade good)
   - "Rice" as PERSON (surname) vs COMMODITY (the crop)

## Output Format

```json
{
  "PERSON": ["King George III", "William Penn"],
  "ORGANIZATION": ["East India Company"],
  "GPE": ["Virginia", "London"],
  "LOCATION": ["Atlantic Ocean"],
  "DATE": ["1776"],
  "MONEY": ["five pounds"],
  "NORP": ["British", "Quakers"],
  "EVENT": ["Boston Tea Party"],
  "WORK_OF_ART": ["Common Sense"],
  "LAW": ["Navigation Acts"],
  "COMMODITY": ["sugar", "tobacco", "rum"],
  "PRODUCT": ["cloth"],
  "SHIP": ["Mayflower"],
  "LANGUAGE": ["Latin"]
}
```

## Version History

- **v1**: Basic OntoNotes categories
- **v2**: Added SHIP category for maritime texts
- **v3**: Added COMMODITY category for Atlantic trade goods (current)

## Notes on Silver Standard Development

This schema supports a multi-model approach to creating training data:
- Run multiple LLMs (Gemini, Claude, Qwen, DeepSeek) on same texts
- Use agreement across models as confidence signal
- Supplement with string matching using historical gazetteers
- Human review for disambiguation and edge cases

Key commodities for Atlantic world string matching:
`sugar, tobacco, cotton, rum, molasses, indigo, rice, furs, coffee, cocoa, tea, silk, spices, slaves`
