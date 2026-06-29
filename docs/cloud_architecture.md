# Section 03.6 — Cloud-Native Architecture Design
## Airbnb Bangkok Data Engineering Pipeline

**Author:** Imasha Ranasinghe  
**Assignment:** Expernetic Data Engineer Intern  
**Date:** June 2026  

---

## Table of Contents

1. [Overview](#overview)
2. [Scalable Multi-City Architecture](#scalable-multi-city-architecture)
3. [Calendar Dataset Partitioning Strategy](#calendar-dataset-partitioning-strategy)
4. [Change Data Capture (CDC) Strategy](#change-data-capture-cdc-strategy)
5. [Cloud-Native Implementation (AWS)](#cloud-native-implementation-aws)
6. [Containerization with Docker](#containerization-with-docker)
7. [Data Quality as Code](#data-quality-as-code)
8. [Production Readiness](#production-readiness)
9. [Cost Optimization](#cost-optimization)
10. [Architecture Decision Log](#architecture-decision-log)

---

## 1. Overview

The current local pipeline processes a single city (Bangkok) using
DuckDB and Python scripts running on a developer laptop. This document
describes how that pipeline would evolve into a production-grade,
cloud-native system capable of processing 50+ cities concurrently
with full monitoring, alerting, and cost optimization.

### Current State vs Target State

| Dimension | Current (Local) | Target (Cloud-Native) |
|-----------|----------------|----------------------|
| Cities | 1 (Bangkok) | 50+ concurrent |
| Execution | Manual scripts | Orchestrated DAGs |
| Storage | Local CSV files | S3 + Delta Lake |
| Database | DuckDB (local) | Athena + Redshift |
| Monitoring | Log files | CloudWatch + PagerDuty |
| Scalability | Single machine | Auto-scaling ECS |
| Schedule | Ad hoc | Hourly/daily triggers |
| Cost | ~$0 (local) | ~$300–800/month |

---

## 2. Scalable Multi-City Architecture

### What Changes When Moving from 1 to 50+ Cities
┌─────────────────────────────────────────────────────────────┐

│                    INGESTION LAYER                          │

│                                                             │

│  City Config Registry (S3/DynamoDB)                         │

│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │

│  │ Bangkok  │ │  London  │ │  Tokyo   │ │  NYC     │ ...   │

│  │ config   │ │ config   │ │ config   │ │ config   │       │

│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘      │

│       │             │             │             │            │

│       └─────────────┴──────┬──────┴─────────────┘          │

│                             │                               │

│                    ┌────────▼────────┐                      │

│                    │  AWS SQS Queue  │                      │

│                    │  (city tasks)   │                      │

│                    └────────┬────────┘                      │

└─────────────────────────────┼───────────────────────────────┘

│

┌─────────────────────────────▼───────────────────────────────┐

│                   PROCESSING LAYER                          │

│                                                             │

│           ECS Fargate Worker Pool (auto-scaling)            │

│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │

│  │ Worker 1 │ │ Worker 2 │ │ Worker 3 │ │ Worker N │      │

│  │ Bangkok  │ │ London   │ │ Tokyo    │ │ ...      │      │

│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘      │

│       │             │             │             │            │

│       └─────────────┴──────┬──────┴─────────────┘          │

└─────────────────────────────┼───────────────────────────────┘

│

┌─────────────────────────────▼───────────────────────────────┐

│                    STORAGE LAYER                            │

│                                                             │

│   S3 Data Lake (partitioned by city/date)                   │

│   ┌─────────────────────────────────────────────────┐      │

│   │  s3://airbnb-data/                              │      │

│   │    raw/{city}/{scrape_date}/listings.csv.gz     │      │

│   │    raw/{city}/{scrape_date}/calendar.csv.gz     │      │

│   │    raw/{city}/{scrape_date}/reviews.csv.gz      │      │

│   │    cleaned/{city}/{scrape_date}/master.parquet  │      │

│   │    analytics/{city}/fact_listings.parquet       │      │

│   └─────────────────────────────────────────────────┘      │

└─────────────────────────────────────────────────────────────┘

│

┌─────────────────────────────▼───────────────────────────────┐

│                   ANALYTICS LAYER                           │

│                                                             │

│   AWS Athena ──────────────────────── Redshift Serverless   │

│   (ad hoc SQL on S3)                  (BI & dashboards)     │

│                                                             │

│   QuickSight / Streamlit Dashboard                          │

└─────────────────────────────────────────────────────────────┘
### Key Architectural Changes for 50+ Cities

**1. Configuration-Driven Processing**
Each city is defined in a JSON config stored in S3/DynamoDB:

```json
{
  "city_id": "bangkok_th",
  "display_name": "Bangkok, Thailand",
  "inside_airbnb_url": "https://insideairbnb.com/...",
  "timezone": "Asia/Bangkok",
  "currency": "THB",
  "lat_bounds": [13.0, 14.5],
  "lon_bounds": [100.0, 101.5],
  "scrape_frequency": "monthly",
  "active": true
}
```

**2. Task Queue Architecture**
Instead of running cities sequentially, each city becomes a
task pushed to an SQS queue. ECS Fargate workers poll the queue
and process cities in parallel — scaling from 1 to 50 workers
automatically based on queue depth.

**3. Idempotent Pipeline Design**
Every pipeline step checks whether output already exists for
a given `(city, scrape_date)` partition before processing.
This allows safe retries without data duplication.

**4. Shared Dimension Tables**
While fact tables are partitioned by city, dimension tables
(dim_date, dim_room, dim_property) are global and shared
across all cities, reducing storage redundancy.

---

## 3. Calendar Dataset Partitioning Strategy

The calendar dataset is the largest file:
- Bangkok alone: 10.5M rows (28,806 listings × 365 days)
- 50 cities: ~500M rows

### Partitioning Design
S3 Partition Structure:

s3://airbnb-data/analytics/calendar/

city=bangkok/

year=2025/

month=01/

calendar.parquet   (~85MB compressed)

month=02/

calendar.parquet

...

city=london/

year=2025/

month=01/

calendar.parquet
**Why partition by city → year → month:**

- Most analytical queries filter by city first
- Seasonal analysis queries by month — this eliminates
  full table scans
- Athena charges per TB scanned — partition pruning
  reduces cost by ~90% for typical queries
- Each partition file stays under 128MB (optimal for
  Parquet row groups)

### Parquet Configuration

```python
# Optimal Parquet settings for calendar data
import pyarrow as pa
import pyarrow.parquet as pq

pq.write_table(
    table,
    "calendar.parquet",
    compression="snappy",        # Fast read, good compression
    row_group_size=100_000,      # Optimal for Athena
    use_dictionary=True,         # Efficient for low-cardinality cols
    write_statistics=True,       # Enables min/max pruning
)
```

### Query Performance Impact

| Query Type | Without Partitioning | With Partitioning | Improvement |
|-----------|---------------------|------------------|-------------|
| Single city, single month | Scan 500M rows | Scan 1M rows | 99.8% reduction |
| Single city, full year | Scan 500M rows | Scan 12M rows | 97.6% reduction |
| All cities, single month | Scan 500M rows | Scan 50M rows | 90% reduction |

---

## 4. Change Data Capture (CDC) Strategy

Inside Airbnb scrapes data monthly. Each new scrape contains
the current state of all listings — not just changes.
CDC allows us to detect what changed without storing
the full dataset every month.

### CDC Design for Listings Table
Monthly Scrape Arrives

│

▼

┌───────────────────┐

│  Load new scrape  │

│  into staging     │

│  table            │

└────────┬──────────┘

│

▼

┌───────────────────┐      ┌─────────────────────┐

│  Compare staging  │      │  Current production  │

│  vs production    │◄─────│  listings table      │

│  using hash diff  │      └─────────────────────┘

└────────┬──────────┘

│

┌────┴─────┐

│          │

▼          ▼

┌────────┐ ┌────────┐ ┌──────────────┐

│  NEW   │ │CHANGED │ │   DELETED    │

│listings│ │listings│ │  (no longer  │

│        │ │        │  in scrape)   │

└───┬────┘ └───┬────┘ └──────┬───────┘

│           │             │

▼           ▼             ▼

INSERT      UPDATE         Soft DELETE

+ SCD          (set

Type 2         active=False)

history
### SCD Type 2 Implementation

For the listings table, we implement Slowly Changing
Dimension Type 2 to track price and availability changes:

```sql
-- SCD Type 2 listings history table
CREATE TABLE listings_history (
    history_key     INTEGER PRIMARY KEY,
    listing_id      BIGINT NOT NULL,

    -- Tracked attributes (changes trigger new row)
    price           DOUBLE,
    room_type       VARCHAR,
    minimum_nights  INTEGER,
    availability_365 INTEGER,

    -- SCD Type 2 metadata
    valid_from      DATE NOT NULL,
    valid_to        DATE,           -- NULL = current record
    is_current      BOOLEAN DEFAULT TRUE,
    change_type     VARCHAR,        -- INSERT / UPDATE / DELETE

    -- Hash for change detection
    row_hash        VARCHAR,
);
```

### CDC Detection Logic (Python)

```python
import hashlib
import pandas as pd

def compute_row_hash(row, tracked_cols):
    """
    Compute MD5 hash of tracked columns.
    Change detected if hash differs from previous scrape.
    """
    values = "|".join(str(row[c]) for c in tracked_cols)
    return hashlib.md5(values.encode()).hexdigest()

def detect_changes(current_df, new_df, tracked_cols, key_col="id"):
    """
    Compare current and new scrape.
    Returns: new_records, changed_records, deleted_records
    """
    current_df["row_hash"] = current_df.apply(
        lambda r: compute_row_hash(r, tracked_cols), axis=1
    )
    new_df["row_hash"] = new_df.apply(
        lambda r: compute_row_hash(r, tracked_cols), axis=1
    )

    current_ids = set(current_df[key_col])
    new_ids     = set(new_df[key_col])

    # New listings not in current
    new_records = new_df[~new_df[key_col].isin(current_ids)]

    # Deleted listings not in new scrape
    deleted_records = current_df[~current_df[key_col].isin(new_ids)]

    # Changed listings (same ID, different hash)
    merged = current_df[[key_col, "row_hash"]].merge(
        new_df[[key_col, "row_hash"]],
        on=key_col, suffixes=("_current", "_new")
    )
    changed_ids = merged[
        merged["row_hash_current"] != merged["row_hash_new"]
    ][key_col]
    changed_records = new_df[new_df[key_col].isin(changed_ids)]

    return new_records, changed_records, deleted_records
```

### Incremental Processing Logic

```python
def incremental_pipeline(city_id, scrape_date):
    """
    Process only new/changed data without full reprocessing.
    """
    last_run = get_last_successful_run(city_id)

    if last_run is None:
        # First run — full load
        run_full_pipeline(city_id, scrape_date)
    else:
        # Incremental — only process changes
        new, changed, deleted = detect_changes(
            load_current(city_id),
            load_new_scrape(city_id, scrape_date),
            tracked_cols=["price", "room_type",
                         "minimum_nights", "availability_365"]
        )

        apply_inserts(new, city_id, scrape_date)
        apply_scd_updates(changed, city_id, scrape_date)
        apply_soft_deletes(deleted, city_id, scrape_date)

        update_run_metadata(city_id, scrape_date,
                           rows_new=len(new),
                           rows_changed=len(changed),
                           rows_deleted=len(deleted))
```

---

## 5. Cloud-Native Implementation (AWS)

### Full AWS Architecture
┌─────────────────────────────────────────────────────────────┐

│                    ORCHESTRATION                            │

│                                                             │

│   Amazon MWAA (Managed Airflow)                             │

│   ┌──────────────────────────────────────────────────┐     │

│   │  DAG: airbnb_monthly_pipeline                    │     │

│   │                                                   │     │

│   │  [trigger] → [ingest] → [profile] → [clean]      │     │

│   │       → [enrich] → [load_dw] → [run_quality]     │     │

│   │       → [notify]                                  │     │

│   └──────────────────────────────────────────────────┘     │

└─────────────────────────────────────────────────────────────┘

│

▼

┌─────────────────────────────────────────────────────────────┐

│                    COMPUTE                                  │

│                                                             │

│   AWS ECS Fargate                                           │

│   • Serverless containers — no EC2 to manage               │

│   • Auto-scales 1–50 workers based on SQS queue depth      │

│   • Each city runs in isolated container                    │

│   • 2 vCPU / 4GB RAM per worker (configurable)             │

│                                                             │

│   AWS Lambda (lightweight tasks)                            │

│   • Trigger pipeline on S3 upload event                    │

│   • Send Slack/email notifications                          │

│   • Health check endpoints                                  │

└─────────────────────────────────────────────────────────────┘

│

▼

┌─────────────────────────────────────────────────────────────┐

│                    STORAGE                                  │

│                                                             │

│   Amazon S3 (Data Lake)                                     │

│   ├── raw/          Raw compressed files from Inside Airbnb │

│   ├── staging/      Intermediate processing outputs         │

│   ├── cleaned/      Validated, cleaned Parquet files        │

│   ├── analytics/    Star schema Parquet tables              │

│   └── reports/      Generated PDF/MD reports                │

│                                                             │

│   Storage classes:                                          │

│   • raw/ → S3 Intelligent-Tiering (auto cost-optimize)     │

│   • analytics/ → S3 Standard (frequent access)             │

│   • reports/ → S3 Standard-IA (infrequent access)          │

└─────────────────────────────────────────────────────────────┘

│

▼

┌─────────────────────────────────────────────────────────────┐

│                    ANALYTICS                                │

│                                                             │

│   AWS Glue Data Catalog                                     │

│   • Automatic schema discovery on S3 Parquet files          │

│   • Makes data queryable via Athena instantly               │

│                                                             │

│   Amazon Athena                                             │

│   • Serverless SQL on S3 — pay per query                   │

│   • Used for ad hoc analysis and data validation            │

│   • ~$5 per TB scanned (partitioning reduces this 90%)     │

│                                                             │

│   Amazon Redshift Serverless                                │

│   • BI dashboards and scheduled reports                    │

│   • Auto-pause when not in use (cost saving)               │

│   • COPY from S3 for bulk loads                            │

└─────────────────────────────────────────────────────────────┘

│

▼

┌─────────────────────────────────────────────────────────────┐

│                   MONITORING                                │

│                                                             │

│   Amazon CloudWatch                                         │

│   • Pipeline execution metrics                              │

│   • Custom metrics: rows_processed, null_rate, error_count  │

│   • Dashboards for operational visibility                   │

│                                                             │

│   CloudWatch Alarms → SNS → PagerDuty/Slack                │

│   • Alert on: pipeline failure, SLA breach, cost spike     │

│                                                             │

│   AWS Cost Explorer                                         │

│   • Daily cost tracking per city pipeline                   │

│   • Budget alerts at 80% and 100% of monthly budget        │

└─────────────────────────────────────────────────────────────┘
### Managed Services Selection Rationale

| Service | Alternative Considered | Why This Choice |
|---------|----------------------|----------------|
| ECS Fargate | EC2, Lambda | No server management; scales to zero when idle |
| MWAA (Airflow) | Step Functions, Prefect Cloud | Industry standard; rich operator ecosystem |
| S3 + Parquet | RDS, DynamoDB | Best price/performance for analytical workloads |
| Athena | Redshift (always-on) | Serverless; pay per query; ideal for variable load |
| Redshift Serverless | Redshift provisioned | Auto-pause saves ~70% cost vs always-on cluster |
| Glue Catalog | Manual schema management | Automatic schema discovery; integrates with Athena |

---

## 6. Containerization with Docker

### `docker-compose.yml`

```yaml
version: "3.9"

services:

  # ── Pipeline Runner ──
  pipeline:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: airbnb_pipeline
    environment:
      - CITY=bangkok
      - PYTHONPATH=/app
      - LOG_LEVEL=INFO
    volumes:
      - ./data:/app/data
      - ./reports:/app/reports
      - ./images:/app/images
      - ./database:/app/database
    command: >
      sh -c "
        python pipeline/ingest.py &&
        python pipeline/profile.py &&
        python pipeline/clean.py &&
        python pipeline/enrich.py &&
        python pipeline/load_to_duckdb.py
      "

  # ── Dashboard ──
  dashboard:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: airbnb_dashboard
    ports:
      - "8501:8501"
    volumes:
      - ./data:/app/data
    command: streamlit run dashboard/app.py
      --server.port=8501
      --server.address=0.0.0.0
    depends_on:
      - pipeline

  # ── Jupyter Notebook ──
  notebook:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: airbnb_notebook
    ports:
      - "8888:8888"
    volumes:
      - ./:/app
    command: >
      jupyter notebook
        --ip=0.0.0.0
        --port=8888
        --no-browser
        --allow-root
        --NotebookApp.token=''
```

### `Dockerfile`

```dockerfile
FROM python:3.13-slim

WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download NLTK data
RUN python -c "import nltk; \
    nltk.download('stopwords'); \
    nltk.download('punkt_tab'); \
    nltk.download('vader_lexicon')"

# Copy project
COPY . .

# Create necessary directories
RUN mkdir -p data/raw data/cleaned database \
    reports images appendix

EXPOSE 8501 8888

CMD ["python", "pipeline/ingest.py"]
```

---

## 7. Data Quality as Code

### Great Expectations Suite (Conceptual)

```python
import great_expectations as ge

def build_expectation_suite(df_ge, dataset_name):
    """
    Define data quality expectations as code.
    Runs after every pipeline execution.
    """

    # ── Listings expectations ──
    if dataset_name == "listings":

        # Price must be positive
        df_ge.expect_column_values_to_be_between(
            "price", min_value=1, max_value=100000
        )

        # Coordinates must be within Bangkok bounds
        df_ge.expect_column_values_to_be_between(
            "latitude", min_value=13.0, max_value=14.5
        )
        df_ge.expect_column_values_to_be_between(
            "longitude", min_value=100.0, max_value=101.5
        )

        # ID must be unique
        df_ge.expect_column_values_to_be_unique("id")

        # Room type must be in allowed set
        df_ge.expect_column_values_to_be_in_set(
            "room_type",
            ["Entire Home/Apt", "Private Room",
             "Shared Room", "Hotel Room", "Other"]
        )

        # Null rate on price must be < 5%
        df_ge.expect_column_values_to_not_be_null(
            "price",
            mostly=0.95
        )

    # ── Calendar expectations ──
    elif dataset_name == "calendar":
        df_ge.expect_column_values_to_be_in_set(
            "available", [True, False]
        )
        df_ge.expect_column_values_to_not_be_null(
            "listing_id"
        )

    return df_ge.get_expectation_suite()
```

### dbt Tests (Conceptual)

```yaml
# models/schema.yml
version: 2

models:
  - name: fact_listings
    description: "Central fact table for listing analytics"
    columns:
      - name: listing_id
        tests:
          - unique
          - not_null

      - name: price
        tests:
          - not_null
          - dbt_utils.accepted_range:
              min_value: 1
              max_value: 100000

      - name: room_key
        tests:
          - not_null
          - relationships:
              to: ref('dim_room')
              field: room_key

  - name: dim_host
    columns:
      - name: host_key
        tests:
          - unique
          - not_null
```

---

## 8. Production Readiness

### Monitoring Strategy
Metric                    Alert Threshold    Action

─────────────────────────────────────────────────────────

Pipeline failure rate     > 5% of cities    PagerDuty P1

Row count drop            > 20% vs baseline  Slack warning

Null rate (price col)     > 10%             Slack warning

Pipeline duration         > 2× baseline     Slack warning

S3 storage cost           > $50/day         Email alert

Athena query cost         > $20/day         Email alert
### SLA Tracking

| Pipeline Stage | SLA Target | Measurement |
|---------------|-----------|-------------|
| Ingest | < 30 min per city | CloudWatch timer |
| Profile | < 10 min per city | CloudWatch timer |
| Clean + Enrich | < 20 min per city | CloudWatch timer |
| DW Load | < 15 min per city | CloudWatch timer |
| Full pipeline | < 75 min per city | End-to-end timer |
| Dashboard refresh | < 5 min after load | Synthetic monitor |

### Error Handling & Retry Logic

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=60),
    reraise=True
)
def download_city_data(city_id, scrape_date):
    """
    Download with automatic retry.
    Retries: immediately, after 4s, after 16s.
    """
    url = get_city_url(city_id, scrape_date)
    response = requests.get(url, timeout=120)
    response.raise_for_status()
    return response.content
```

---

## 9. Cost Optimization

### Monthly Cost Estimate (50 Cities)

| Service | Usage | Est. Monthly Cost |
|---------|-------|------------------|
| ECS Fargate | 50 cities × 75min × 2vCPU/4GB | ~$45 |
| S3 Storage | ~500GB raw + 200GB Parquet | ~$18 |
| Athena | ~2TB scanned/month (with partitioning) | ~$10 |
| Redshift Serverless | 8 RPU × 10hrs/day | ~$120 |
| MWAA (Airflow) | Small environment | ~$80 |
| CloudWatch | Metrics + logs | ~$15 |
| Data Transfer | ~50GB/month | ~$5 |
| **Total** | | **~$293/month** |

### Cost Reduction Strategies

**1. S3 Intelligent-Tiering**
Raw files older than 30 days auto-move to cheaper storage
tiers, reducing raw storage cost by ~60%.

**2. Athena Partition Pruning**
Partitioning by city/year/month reduces data scanned per
query by ~90%, cutting Athena costs proportionally.

**3. Redshift Auto-Pause**
Serverless Redshift pauses automatically after 5 minutes
of inactivity — saves ~70% vs always-on provisioned cluster.

**4. Spot Instances for Batch Processing**
ECS Fargate Spot reduces compute cost by up to 70%
for non-time-critical batch pipeline runs.

**5. Parquet + Snappy Compression**
Parquet with Snappy compression reduces storage footprint
by ~75% vs raw CSV and speeds up Athena queries 5–10×.

---

## 10. Architecture Decision Log

### Decision 1: AWS over GCP or Azure

**Options:** AWS, GCP (BigQuery + Dataflow), Azure (Synapse)  
**Chosen:** AWS  
**Rationale:** Largest ecosystem, most mature managed services for
this use case, strongest Airflow (MWAA) support, and industry
standard for data engineering roles.  
**Trade-off:** Slightly higher learning curve vs GCP's unified
BigQuery offering. GCP would be simpler for pure SQL analytics.

---

### Decision 2: Parquet over Delta Lake / Iceberg

**Options:** Raw CSV, Parquet, Delta Lake, Apache Iceberg  
**Chosen:** Parquet (with potential upgrade to Iceberg)  
**Rationale:** Parquet is universally supported, simpler to
implement, and sufficient for monthly batch workloads. Delta
Lake/Iceberg adds ACID transactions and time travel — valuable
for CDC but adds operational complexity.  
**Trade-off:** No built-in ACID transactions. If concurrent
writes become an issue, migrate to Iceberg.

---

### Decision 3: ECS Fargate over AWS Lambda

**Options:** AWS Lambda, ECS Fargate, EC2  
**Chosen:** ECS Fargate  
**Rationale:** Lambda has a 15-minute timeout — insufficient
for processing Bangkok calendar (10.5M rows). Fargate runs
as long as needed, scales to zero when idle, and requires
no server management.  
**Trade-off:** Slightly higher cost than Lambda for short tasks,
but Lambda's timeout makes it unsuitable for this workload.

---

### Decision 4: MWAA over Prefect or Step Functions

**Options:** AWS Step Functions, Prefect Cloud, MWAA (Airflow)  
**Chosen:** MWAA (Managed Apache Airflow)  
**Rationale:** Airflow is the industry standard for data
pipeline orchestration. The DAG-based approach naturally
models the pipeline dependencies. MWAA removes the
operational burden of managing Airflow infrastructure.  
**Trade-off:** MWAA is the most expensive orchestration option
(~$80/month). Step Functions would be cheaper but less
expressive for complex DAG dependencies.

---

*Document prepared for Expernetic Data Engineer Intern Assessment*  
*Author: Imasha Ranasinghe | June 2026*