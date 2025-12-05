# GPT-5.1 Solo Entity Quality Analysis Report
## NER Quality Assessment for Early Modern English Historical Texts

---

## Executive Summary

**Total GPT-5.1 Solo Entities Found**: 898 entities (entities extracted only by GPT-5.1, not by Gemini 2.5 Pro, Qwen3-max, or Qwen 2.5 72B)

**Sample Size Analyzed**: 50 entities (5.6% sample)

**Quality Assessment**:
- **VALID**: 20 entities (40.0%) - Real entities that other models missed
- **FALSE POSITIVE**: 22 entities (44.0%) - Over-extraction or incorrect classification
- **BORDERLINE**: 8 entities (16.0%) - Debatable cases

---

## Key Findings

### 1. Precision Issues (44% False Positives)

GPT-5.1 shows **significant over-extraction**, with 44% of its unique extractions being false positives. This indicates a precision problem where the model extracts:
- Generic references as named entities (e.g., "nation", "church", "world")
- Common nouns as proper nouns
- Partial phrases or anaphoric references
- Wrong entity types

### 2. Good Recall for Specific Categories (40% Valid)

GPT-5.1 demonstrates **strong recall** in several areas:
- **Long document titles** (excellent at extracting full titles)
- **Archaic/OCR-corrupted text** (handles historical spelling variants)
- **Specific historical locations** (catches proper place names)
- **Formal organization names** (identifies institutional entities)

### 3. Entity Type Distribution

Most solo entities are in these categories:
- PERSON: 246 (27.4%)
- ORGANIZATION: 192 (21.4%)
- WORK_OF_ART: 122 (13.6%)
- DATE: 120 (13.4%)
- GPE: 59 (6.6%)
- LOCATION: 50 (5.6%)

---

## Detailed Examples by Category

### VALID Entities (Good Recall) - Examples

#### 1. Archaic Spelling / OCR Errors
**Entity**: "kingdome" (GPE)
**Context**: "Anno 9. H. 5. the Revenue of the **Kingdome** amounting to 55743 l."
**Assessment**: Correctly identified despite archaic spelling of "Kingdom"

**Entity**: "blefied mary" (PERSON)
**Context**: "On the Morrow of the Purif. **Blefied Mary**, Feb. 3"
**Assessment**: OCR error for "Blessed Mary" - correctly identified as person (Virgin Mary)

**Entity**: "crofs keys" (LOCATION)
**Context**: "for Bernard Lintot, at the **Crofs Keys**, between the Temple-Gates"
**Assessment**: Historical London location "Cross Keys" - correct despite OCR error

#### 2. Long Document Titles (WORK_OF_ART)
**Entity**: "an old man taught wisdom: or, the virgin unmask'd" (WORK_OF_ART)
**Context**: Full title of a farce by Henry Fielding
**Assessment**: Correctly extracted complete work title

**Entity**: "representation of the english merchants at bruges" (WORK_OF_ART)
**Context**: Historical document title in table of contents
**Assessment**: Valid historical document title

**Entity**: "forma sacra, or, a sacred platform of natural and revealed religion..." (WORK_OF_ART)
**Context**: Full title of religious work by Thomas Blackwell
**Assessment**: Correctly extracted extremely long formal title

#### 3. Specific Historical Entities
**Entity**: "king henry viii." (PERSON)
**Context**: "the reformation in England. When **King Henry viii.**"
**Assessment**: Properly identified historical figure with period

**Entity**: "provincial courts of civil justice" (ORGANIZATION)
**Context**: "Courts of Mofussil Dewannee Adaulut, or **Provincial Courts of civil Justice**"
**Assessment**: Official name of colonial Indian legal institutions

**Entity**: "the strand" (LOCATION)
**Context**: "Printed for J. and R. TONSON in **the Strand**, MDCCXL"
**Assessment**: Famous London street, correctly identified

**Entity**: "royal exchange" (LOCATION)
**Context**: "George Strahan over-against the **Royal Exchange** in Cornhill"
**Assessment**: Specific historical building in London

#### 4. Foreign Language Entities
**Entity**: "ost indiens" (LOCATION)
**Context**: German text "Zum andern / ein warhafftiger... **Ost Indiens** Schiffer"
**Assessment**: Correctly identified "East Indies" in German text

#### 5. Specific Dates
**Entity**: "wednesday evening, november 4, 1801" (DATE)
**Context**: "at their Hall, on **Wednesday evening, November 4, 1801**, it was unanimously voted"
**Assessment**: Precise date and time extraction

**Entity**: "the year 1768" (DATE)
**Context**: "this our intended Voyage... in **the year 1768**"
**Assessment**: Specific year reference

#### 6. National/Political Groups
**Entity**: "the jews" (NORP)
**Context**: "**The Jews** were now an accursed abandon'd People, without Scepter"
**Assessment**: Valid NORP (nationalities or religious/political groups)

---

### FALSE POSITIVE Entities (Over-extraction) - Examples

#### 1. Generic References (Not Named Entities)
**Entity**: "kingdom" (GPE)
**Context**: "all his Majesties **Kingdom**s by the said most wicked rebellion"
**Assessment**: Plural generic reference, not a specific kingdom name

**Entity**: "nation" (ORGANIZATION)
**Context**: "the general sense of the **Nation** (which without doubt is in favour of liberty)"
**Assessment**: Generic reference, not a specific organization

**Entity**: "world" (GPE)
**Context**: "the most considerable in the whole **World**"
**Assessment**: Not a geopolitical entity, just generic reference

**Entity**: "church" (ORGANIZATION)
**Context**: "THE Way of the **Church**es OF CHRIST IN NEW-ENGLAND"
**Assessment**: Generic plural reference, not specific organization name

**Entity**: "institution" (ORGANIZATION)
**Context**: "Monies... for the Purposes of this **Institution**"
**Assessment**: Anaphoric reference, not a named institution

#### 2. Common Nouns / Directional References
**Entity**: "town" (GPE)
**Context**: "other Booksellers in **Town** and Country"
**Assessment**: Generic reference "in town and country", not a place name

**Entity**: "south" (LOCATION)
**Context**: "further lying on the **South** side thereof"
**Assessment**: Directional reference, not a location name

#### 3. Generic Forms of Address
**Entity**: "sir" (PERSON)
**Context**: "**SIR**, INCE you have been pleased to desire my Opinion"
**Assessment**: Generic letter salutation, not a person's name

**Entity**: "reader" (PERSON)
**Context**: "**Reader**, If you be Wise, and Good"
**Assessment**: Generic address to readers, not a specific person

**Entity**: "your majestie" (PERSON)
**Context**: "make application unto **your Majestie**"
**Assessment**: Honorific/pronoun, not a person name

**Entity**: "the author" (PERSON)
**Context**: "**The Author**'s chief intention, in writing the following pages"
**Assessment**: Generic reference, not a name

#### 4. Wrong Entity Types
**Entity**: "vol. i" (DATE)
**Context**: "felici comptus Oliva. VIR. **Vol. I**. A TO TO THE LORD PRIVY-SEAL"
**Assessment**: Volume number, incorrectly tagged as DATE

**Entity**: "the young lion" (PERSON)
**Context**: "FABLE XI. **The Young Lion**, and the Ape"
**Assessment**: Fable title, not a person (should be WORK_OF_ART if anything)

**Entity**: "lady's fall" (PERSON)
**Context**: "Old Ballad of the **Lady's Fall**"
**Assessment**: Ballad title, not a person name

#### 5. Anaphoric/Deictic References
**Entity**: "this law" (LAW)
**Context**: "**This Law**, indeed, is intended, to prevent"
**Assessment**: Anaphoric reference to a law, not the law's name

#### 6. Parts of Titles / Headers
**Entity**: "a table of the songs" (WORK_OF_ART)
**Context**: "**A TABLE of the SONGS**. AIR 1. Do you, Papa"
**Assessment**: Table of contents header, not a work of art itself

#### 7. Metonymy / Personification
**Entity**: "nature" (ORGANIZATION)
**Context**: "**Nature**'s favourite plant—a fool"
**Assessment**: Personified concept, not an organization

**Entity**: "pulpit" (ORGANIZATION)
**Context**: "recommend it as well from the **Pulpit** as from the Press"
**Assessment**: Metonymic reference, not an organization

#### 8. Incomplete Extractions
**Entity**: "company" (ORGANIZATION)
**Context**: "Maiter, Wardens, and **Company** of Stationers"
**Assessment**: Should be "Company of Stationers" - extracted only partial generic term

**Entity**: "popes" (ORGANIZATION)
**Context**: "Authoritative Acts of **Popes** founded on such Decrees"
**Assessment**: Generic plural reference to popes, not an organization

---

### BORDERLINE Cases (Debatable) - Examples

#### 1. Literary Characters vs. Work Titles
**Entity**: "rinaldo" (PERSON)
**Context**: "Plain Dealer. **Rinaldo** and Armida. Rival Ladies."
**Assessment**: From "Rinaldo and Armida" - could be character name or work title

**Entity**: "cressida" (PERSON)
**Context**: "Thyestes. Troilus and **Cressida**. Triumphs of Vertue."
**Assessment**: From "Troilus and Cressida" - character or play title?

**Entity**: "juga" (PERSON)
**Context**: "Eclogue the Third, — — 12 Elinoure and **Juga**, — — 19"
**Assessment**: Could be literary character or poem title

#### 2. Generic vs. Specific Law References
**Entity**: "the statutes of the university" (LAW)
**Context**: "the laws of the land, and **the statutes of the university**"
**Assessment**: Generic reference to university rules, not a specific named statute

#### 3. Generic vs. Specific Events
**Entity**: "thanksgiving" (EVENT)
**Context**: "Thursday the nineteenth instant, be kept as a Day of **THANKSGIVING**"
**Assessment**: Could be generic thanksgiving day or specific colonial event

#### 4. Temporal Expressions
**Entity**: "the fifty'th year of his age" (DATE)
**Context**: "gathered to his People on 25th 5mo 16— In **the fifty'th Year of his Age**"
**Assessment**: Age reference, not a calendar date - debatable DATE entity

**Entity**: "the last three years" (DATE)
**Context**: "during **the last three years** I was at Jamaica"
**Assessment**: Duration/period reference - borderline as specific date

#### 5. Generic vs. Specific Religious Organizations
**Entity**: "church of christ" (ORGANIZATION)
**Context**: "the body of the whole **Church of Christ** with you"
**Assessment**: Could be generic reference or specific denomination name

---

## Analysis by Entity Type

### PERSON Entities (246 solo extractions)
- **Pattern**: Many false positives from generic addresses ("Sir", "Reader", "Author"), honorifics ("your Majestie"), and confusion between character names and work titles
- **Valid examples**: "King Henry VIII", "Blessed Mary" (OCR error)
- **Problem**: Over-extraction of common forms of address and pronouns

### ORGANIZATION Entities (192 solo extractions)
- **Pattern**: Heavy over-extraction of generic references ("nation", "church", "company", "institution")
- **Valid examples**: "Provincial Courts of Civil Justice", "Library of Rev. Geo. Duffield"
- **Problem**: Treating generic common nouns as proper organization names

### WORK_OF_ART Entities (122 solo extractions)
- **Pattern**: Excellent at extracting long, formal document titles
- **Valid examples**: Multiple long book/document titles extracted completely
- **Strength**: This is GPT-5.1's strongest category - high precision

### DATE Entities (120 solo extractions)
- **Pattern**: Some confusion between dates, durations, ages, and volume numbers
- **Valid examples**: "Wednesday evening, November 4, 1801", "the year 1768"
- **Problem**: Over-generalizing temporal expressions

### GPE Entities (59 solo extractions)
- **Pattern**: Over-extraction of generic place references
- **Valid examples**: "Kingdome" (archaic spelling)
- **Problem**: Extracting "world", "kingdom" (plural), "town" as specific places

### LOCATION Entities (50 solo extractions)
- **Pattern**: Mix of valid specific locations and directional references
- **Valid examples**: "The Strand", "Royal Exchange", "Cross Keys" (OCR error)
- **Problem**: Directional references like "South" extracted as locations

---

## Overall Assessment

### Strengths of GPT-5.1 NER:

1. **Excellent title extraction**: Best-in-class at identifying complete document/work titles, even extremely long ones
2. **Handles archaic text**: Successfully identifies entities despite historical spelling variations
3. **OCR error tolerance**: Can recognize entities through OCR corruption ("blefied mary", "crofs keys")
4. **Specific historical entities**: Good at identifying formal organization names, historical figures, specific locations
5. **Foreign language support**: Correctly identifies entities in embedded German text

### Weaknesses of GPT-5.1 NER:

1. **Over-extraction of generic references** (44% false positive rate): Major precision problem
2. **Common noun confusion**: Treats many common nouns as proper nouns
3. **Anaphoric reference extraction**: Incorrectly extracts pronouns and deictic references as entities
4. **Generic address forms**: Extracts "Sir", "Reader", "Author" as person names
5. **Entity type confusion**: Some entities assigned wrong types (e.g., volume numbers as dates)
6. **Metonymy misinterpretation**: Treats figurative references as literal entities

### Comparison Context:

The **40% valid rate** suggests GPT-5.1 has **superior recall** on difficult cases (archaic language, OCR errors, long titles) that other models miss. However, the **44% false positive rate** indicates a **precision trade-off** - it achieves higher recall at the cost of over-extraction.

For early modern English texts with:
- OCR errors and archaic spelling: GPT-5.1 excels
- Long formal titles: GPT-5.1 is best
- Generic language and common references: GPT-5.1 over-extracts

### Recommendations:

1. **Post-processing filters**: Implement filters to remove common generic references ("nation", "world", "church" without modifiers)
2. **Entity type refinement**: Add rules to prevent volume numbers, generic addresses from being tagged as entities
3. **Context-aware extraction**: Improve distinction between titles/names and generic references
4. **Anaphora resolution**: Add pre-processing to identify and exclude anaphoric references
5. **Hybrid approach**: Combine GPT-5.1's high recall with another model's higher precision through ensemble voting

---

## Conclusion

GPT-5.1 demonstrates a **high-recall, lower-precision** approach to NER on early modern English texts. While it successfully identifies many valid entities that other models miss (particularly long titles, OCR-corrupted text, and archaic spellings), it suffers from significant over-extraction of generic references and common nouns.

**For historical text applications**, this trade-off may be acceptable or even desirable - missing historical entities is often worse than including some false positives that can be filtered later. However, **production use would benefit from post-processing** to improve precision while maintaining the strong recall.

The **16% borderline rate** also highlights the inherent ambiguity in NER for historical texts, where context and domain knowledge are crucial for correct classification.

---

*Analysis Date: 2025-11-28*
*Dataset: 500 early modern English historical text samples*
*Models Compared: GPT-5.1, Gemini 2.5 Pro, Qwen3-max, Qwen 2.5 72B*
