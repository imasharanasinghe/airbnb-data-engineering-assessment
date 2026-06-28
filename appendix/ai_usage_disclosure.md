# AI Usage Disclosure

**Assignment:** Expernetic Data Engineer Intern — Technical Assessment  
**Author:** Imasha Ranasinghe  
**Date:** June 2026  

---

## AI Tools Used

| Tool | Version | Purpose |
|------|---------|---------|
| Claude (Anthropic) | Claude Sonnet 4.6 | Primary AI coding assistant |

---

## AI-Assisted Sections

| Section | What Was AI-Assisted |
|---------|---------------------|
| Pipeline scaffolding | Initial structure of `ingest.py`, `profile.py`, `clean.py`, `enrich.py` |
| SQL schema | Star schema DDL skeleton for `schema.sql` |
| EDA structure | Chart function scaffolding in `eda.py` |
| Statistical tests | Test selection guidance and code structure in `statistical_analysis.py` |
| README | Structure and formatting suggestions |

---

## How I Used AI

Claude was used as a **pair programming assistant** — similar to GitHub Copilot.
I described what I needed in natural language, reviewed every code block generated,
ran it against real data, debugged errors myself, and modified outputs to match
the actual Bangkok dataset structure.

---

## Output Validation

- Every pipeline script was run locally against real Bangkok Airbnb data
- Errors were debugged and fixed iteratively
- Statistical test selections were cross-checked against course materials
- Business interpretations are entirely my own analysis

---

## Modifications Made

- Fixed `idxmax()` NaN crash in `enrich.py` calendar aggregation
- Fixed `boxplot() order` parameter incompatibility in `eda.py`
- Adjusted Bangkok geographic bounds for coordinate validation
- Modified review score join logic when `reviews_summary` file was absent

---

## Critical Assessment

- AI-generated code sometimes used deprecated pandas APIs — caught and fixed
- Some statistical test code required adjustment for the specific distributions
  found in the Bangkok dataset
- Business interpretations were rewritten entirely in my own words

---

## Key Prompts Used (Sample)

1. *"Build an ingestion pipeline for Inside Airbnb data with logging"*
2. *"Create a star schema for Airbnb listings in DuckDB"*
3. *"Write Mann-Whitney U test for H1: entire home vs private room pricing"*
4. *"Fix this error: idxmax() returns NaN indices"*

---

*Disclosure prepared in accordance with Section 10 of the assignment brief.*