# 🏠 Airbnb Bangkok — Data Engineering Assessment
### Expernetic (Pvt) Ltd · Talent Assessment Program · Data Engineer Intern

![Python](https://img.shields.io/badge/Python-3.13-blue)
![DuckDB](https://img.shields.io/badge/DuckDB-Latest-yellow)
![Status](https://img.shields.io/badge/Status-Completed-green)

---

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Dataset](#dataset)
3. [Project Structure](#project-structure)
4. [Setup Instructions](#setup-instructions)
5. [How to Run](#how-to-run)
6. [Pipeline Architecture](#pipeline-architecture)
7. [Sections Completed](#sections-completed)
8. [Key Findings](#key-findings)
9. [Deliverables Checklist](#deliverables-checklist)
10. [AI Usage Disclosure](#ai-usage-disclosure)
11. [Author](#author)

---

## 📌 Project Overview

This repository contains my submission for the Expernetic Data Engineer Intern
Technical Assessment. The assignment involves building a complete data engineering
and analytics pipeline on the **Inside Airbnb** public dataset for **Bangkok, Thailand**.

The pipeline covers:
- Data ingestion, profiling, cleaning, and enrichment
- Dimensional modeling (star schema) in DuckDB
- Analytical SQL queries
- Exploratory Data Analysis with 17 visualizations
- Formal statistical hypothesis testing (5 hypotheses)
- Business intelligence and actionable recommendations

---

## 📦 Dataset

| Property | Details |
|----------|---------|
| **Source** | [Inside Airbnb](https://insideairbnb.com/get-the-data/) |
| **City** | Bangkok, Thailand |
| **Listings** | 28,806 |
| **Reviews** | 583,333 |
| **Calendar rows** | 10,514,202 |
| **Files used** | listings.csv, listings.csv.gz, calendar.csv.gz, reviews.csv.gz, neighbourhoods.csv |

> **Note:** Raw data files are not included in this repository (too large).
> See [Setup Instructions](#setup-instructions) to download them.

---

## 📁 Project Structure
airbnb-data-engineering-assessment/

│

├── data/

│   ├── raw/                          # Downloaded Airbnb files (gitignored)

│   └── cleaned/                      # Cleaned & enriched outputs (gitignored)

│

├── notebooks/

│   ├── eda.py                        # Section 04 — EDA (17 charts)

│   └── statistical_analysis.py       # Section 05 — Hypothesis testing

│

├── pipeline/

│   ├── ingest.py                     # Data ingestion & validation

│   ├── profile.py                    # Data profiling & quality report

│   ├── clean.py                      # Cleaning & standardization

│   ├── enrich.py                     # Joins, enrichment & master table

│   ├── load_to_duckdb.py             # Star schema loader

│   └── run_queries.py                # Analytical SQL query runner

│

├── sql/

│   ├── schema.sql                    # Star schema DDL (DuckDB)

│   └── analytical_queries.sql        # Section 3.4 — Business SQL queries

│

├── database/

│   └── airbnb.duckdb                 # DuckDB database (gitignored)

│

├── reports/

│   ├── data_quality_report.md        # Section 3.1 — Profiling output

│   ├── cleaning_summary.md           # Section 3.2 — Cleaning summary

│   ├── enrichment_summary.md         # Section 3.3 — Master table summary

│   ├── data_lineage.md               # Section 3.5 — Data lineage

│   ├── analytical_results.md         # Section 3.4 — Query results

│   ├── eda_findings.md               # Section 4 — Business interpretations

│   ├── statistical_findings.md       # Section 5 — Hypothesis test results

│   └── query_results/                # Per-query CSV outputs

│

├── docs/

│   ├── assumptions.md                # Assumptions & decisions log

│   └── decision_log.md               # Engineering decision log

│

├── images/                           # All chart outputs (17 EDA + 8 statistical)

│

├── appendix/

│   └── ai_usage_disclosure.md        # Section 10 — AI usage disclosure

│

├── README.md

├── requirements.txt

└── .gitignore

---

## ⚙️ Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/imasharanasinghe/airbnb-data-engineering-assessment.git
cd airbnb-data-engineering-assessment
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Download the dataset
1. Go to **https://insideairbnb.com/get-the-data/**
2. Scroll to **Thailand → Bangkok**
3. Download all available files:
   - `listings.csv.gz`
   - `listings.csv`
   - `calendar.csv.gz`
   - `reviews.csv.gz`
   - `reviews.csv`
   - `neighbourhoods.csv`
   - `neighbourhoods.geojson`
4. Place all files inside `data/raw/`

---

## ▶️ How to Run

Run each step in order from the project root directory:

### Step 1 — Ingest
```bash
python pipeline/ingest.py
```
Validates and loads all raw files. Outputs: log file in `reports/`.

### Step 2 — Profile
```bash
python pipeline/profile.py
```
Generates data quality report. Output: `reports/data_quality_report.md`

### Step 3 — Clean
```bash
python pipeline/clean.py
```
Cleans and standardizes all datasets. Output: `data/cleaned/*.csv`

### Step 4 — Enrich
```bash
python pipeline/enrich.py
```
Joins all datasets into master table. Output: `data/cleaned/master_listings.csv`

### Step 5 — Load to DuckDB
```bash
python pipeline/load_to_duckdb.py
```
Builds star schema and loads all tables. Output: `database/airbnb.duckdb`

### Step 6 — Run Analytical Queries
```bash
python pipeline/run_queries.py
```
Executes all SQL queries. Output: `reports/analytical_results.md`

### Step 7 — EDA
```bash
python notebooks/eda.py
```
Generates 17 visualizations. Output: `images/fig*.png` + `reports/eda_findings.md`

### Step 8 — Statistical Analysis
```bash
python notebooks/statistical_analysis.py
```
Runs 5 hypothesis tests + regression. Output: `images/stat_*.png` + `reports/statistical_findings.md`

### Step 9 — Interactive Dashboard
```bash
streamlit run dashboard/app.py
```
Opens at http://localhost:8501
Features: 7 analytical pages, real-time filters, interactive Plotly charts

---

## 🏗️ Pipeline Architecture
Raw Data (Inside Airbnb)

│

▼

pipeline/ingest.py

─ Validate files

─ Load into DataFrames

─ Log ingestion summary

│

▼

pipeline/profile.py

─ Null rates & cardinality

─ Outlier detection (IQR)

─ Domain validation

─ Duplicate detection

│

▼

pipeline/clean.py

─ Price standardization

─ Date parsing

─ Room/property normalization

─ Missing value handling

─ Geographic validation

─ Decision log entries

│

▼

pipeline/enrich.py

─ Join listings + reviews

─ Calendar → occupancy + revenue

─ Neighbourhood aggregates

─ Derived fields

│

▼

pipeline/load_to_duckdb.py

─ dim_host

─ dim_location          Star Schema (DuckDB)

─ dim_room         ────────────────────────

─ dim_property          fact_listings

─ dim_date

│

▼

pipeline/run_queries.py

─ 20 analytical SQL queries

─ Pricing, occupancy, host,

geographic, temporal, BI

│

▼

notebooks/eda.py              notebooks/statistical_analysis.py

─ 17 EDA visualizations       ─ 5 hypothesis tests

─ Business interpretations    ─ OLS regression + VIF

─ LOWESS curves
---

## ✅ Sections Completed

| Section | Title | Status | Notes |
|---------|-------|--------|-------|
| 02 | Dataset Familiarization | ✅ Complete | Schema documented, relationships mapped |
| 03.1 | Data Ingestion & Profiling | ✅ Complete | Full quality report generated |
| 03.2 | Data Cleaning & Standardization | ✅ Complete | Decision log included |
| 03.3 | Data Enrichment & Joining | ✅ Complete | Master table: 28,806 × 43 cols |
| 03.4 | Data Modeling | ✅ Complete | Star schema in DuckDB, 20 queries |
| 03.5 | Pipeline Design | ✅ Complete | Modular, logged, documented |
| 03.6 | Advanced Cloud-Native Topics | ✅ Complete | See docs/cloud_architecture.md |
| 04 | Exploratory Data Analysis | ✅ Complete | 17 charts with business interpretation |
| 05 | Statistical Analysis | ✅ Complete | 5 tests + regression + VIF + LOWESS |
| 10 | AI Usage Disclosure | ✅ Complete | See appendix/ |
| 11 | Deliverables | ✅ Complete | All mandatory deliverables included |

| Section | Title | Status | Notes |
|---------|-------|--------|-------|
| 03.6 | Advanced Cloud-Native Topics | ⏭ Skipped | Optional — prioritized depth over breadth |
| 06 | Data Science / ML | ⏭ Skipped | Optional — time constraints |
| 07 | AI/LLM Opportunities | ⏭ Skipped | Optional |
| 08 | Open Innovation | ⏭ Skipped | Optional |

---

## 🔍 Key Findings

| # | Finding | Business Implication |
|---|---------|---------------------|
| 1 | Median listing price is ฿1,200/night with strong right skew | Most listings are budget-mid range; luxury listings inflate the mean |
| 2 | Entire-home listings command ~2× the price of private rooms (p<0.001) | Room type is the single strongest pricing lever for hosts |
| 3 | Top 10% of hosts control ~40% of listings (Gini > 0.5) | Market is moderately concentrated; regulatory attention warranted |
| 4 | Superhost listings score significantly higher (p<0.001) | Superhost program is a genuine quality signal, not just marketing |
| 5 | Neighbourhood explains significant price variance (η²=large, p<0.001) | Location is the primary investment decision factor |
| 6 | Weekend premium exists but effect size is small | Bangkok is less weekend-driven than Western markets |
| 7 | 83%+ of ratings are above 4.5 | Rating inflation is significant — relative ranking more useful than absolute score |

---

## 📦 Deliverables Checklist

### Mandatory
- [x] Source code — organized pipeline with README
- [x] Reproducibility instructions — step-by-step in this README
- [x] Assumptions & decisions log — `docs/assumptions.md`, `docs/decision_log.md`
- [x] Summary: completed work — Sections Completed table above
- [x] Summary: incomplete work — clearly marked as Optional/Skipped above
- [x] AI usage disclosure — `appendix/ai_usage_disclosure.md`

### Optional (High-Value)
- [x] Architecture diagram — Pipeline Architecture section above
- [ ] Jupyter notebooks — scripts provided; convertible via `jupyter nbconvert`
- [ ] Interactive dashboard — not included (time constraints)
- [ ] Docker Compose — not included (time constraints)

---

## 🤖 AI Usage Disclosure

Full disclosure is in `appendix/ai_usage_disclosure.md`.

**Summary:** Claude (Anthropic) was used as an AI coding assistant throughout
this assignment for pipeline scaffolding, code review, and documentation
structuring. All outputs were reviewed, tested, debugged, and validated
personally. Final analytical interpretations and business conclusions
are my own.

---

## 👤 Author

**Imasha Ranasinghe**  
Final Year Undergraduate — Data Science, SLIIT  
📧 imaranasinghe2002@gmail.com  
🔗 [GitHub](https://https://github.com/imasharanasinghe)

**Submission Details**  
GPA: 3.20  
Notice Period: Available from july 2026 
Hybrid Flexibility: Yes