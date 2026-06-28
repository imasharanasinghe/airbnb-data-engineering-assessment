"""
clean.py
--------
Data cleaning and standardization pipeline for Inside Airbnb dataset.
Covers:
  - Price column standardization (remove $, commas → float)
  - Date parsing and standardization
  - Free-text field normalization (room type, property type)
  - Missing value handling (imputation / sentinel / explicit null)
  - Validation rule enforcement (flag/remove bad records)
  - Geographic field standardization
  - Decision log entries for every major choice

Output: data/cleaned/*.csv

Author: Imasha
Assignment: Expernetic Data Engineer Intern - Technical Assessment
City: Bangkok, Thailand
"""

import pandas as pd
import numpy as np
import logging
import json
from pathlib import Path
from datetime import datetime

import sys
sys.path.append(str(Path(__file__).parent))
from ingest import setup_logger, ingest_all

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

CLEANED_DIR = Path("data/cleaned")
CLEANED_DIR.mkdir(parents=True, exist_ok=True)

REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

DECISION_LOG_FILE = Path("docs/decision_log.md")

# Bangkok geographic bounds
BANGKOK_LAT = (13.0, 14.5)
BANGKOK_LON = (100.0, 101.5)

# Price bounds (after cleaning)
PRICE_MIN = 1       # listings at $0 are invalid
PRICE_MAX = 50000   # extreme outlier cap

# Room type normalization map
ROOM_TYPE_MAP = {
    "entire home/apt": "Entire Home/Apt",
    "entire home": "Entire Home/Apt",
    "private room": "Private Room",
    "shared room": "Shared Room",
    "hotel room": "Hotel Room",
    "hotel": "Hotel Room",
}

# Property type normalization map (collapse rare types)
PROPERTY_TYPE_MAP = {
    "entire rental unit": "Apartment",
    "entire condo": "Apartment",
    "entire serviced apartment": "Apartment",
    "private room in rental unit": "Private Room - Apartment",
    "private room in condo": "Private Room - Apartment",
    "entire villa": "Villa",
    "entire home": "House",
    "entire townhouse": "House",
    "entire bungalow": "House",
    "entire guesthouse": "Guesthouse",
    "private room in home": "Private Room - House",
    "private room in guesthouse": "Guesthouse",
    "entire hotel": "Hotel",
    "room in hotel": "Hotel",
    "room in boutique hotel": "Hotel",
}


# ─────────────────────────────────────────────
# DECISION LOG
# ─────────────────────────────────────────────

decision_log_entries = []

def log_decision(decision: str, options: str, chosen: str, tradeoff: str):
    """
    Records an engineering decision to the decision log.
    Required by the assignment brief.
    """
    decision_log_entries.append({
        "decision": decision,
        "options_considered": options,
        "chosen_approach": chosen,
        "tradeoffs_accepted": tradeoff,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })


def write_decision_log():
    """
    Writes all decision log entries to docs/decision_log.md
    """
    DECISION_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Engineering Decision Log",
        "",
        f"**Project:** Expernetic Airbnb Data Engineering Assessment  ",
        f"**Author:** Imasha  ",
        f"**City:** Bangkok, Thailand  ",
        f"**Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        "",
        "---",
        "",
        "> This log documents every significant engineering decision made during",
        "> the pipeline design and implementation, as required by the assignment brief.",
        "",
    ]

    for i, entry in enumerate(decision_log_entries, 1):
        lines += [
            f"## Decision {i}: {entry['decision']}",
            "",
            f"**Options Considered:**  ",
            f"{entry['options_considered']}",
            "",
            f"**Chosen Approach:**  ",
            f"{entry['chosen_approach']}",
            "",
            f"**Trade-offs Accepted:**  ",
            f"{entry['tradeoffs_accepted']}",
            "",
            f"*Logged at: {entry['timestamp']}*",
            "",
            "---",
            "",
        ]

    with open(DECISION_LOG_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"✅ Decision log saved to: {DECISION_LOG_FILE}")


# ─────────────────────────────────────────────
# CLEANING FUNCTIONS
# ─────────────────────────────────────────────

# ── 1. Price Cleaning ──────────────────────────

def clean_price(df: pd.DataFrame,
                col: str,
                logger: logging.Logger) -> pd.DataFrame:
    """
    Standardizes price columns:
    - Removes currency symbols ($, £, €, ฿)
    - Removes thousands separators (,)
    - Casts to float
    - Flags records outside valid price range
    """
    if col not in df.columns:
        logger.warning(f"  Price column '{col}' not found. Skipping.")
        return df

    original_count = len(df)

    # Remove currency symbols and commas
    df[col] = (
        df[col]
        .astype(str)
        .str.replace(r"[$£€฿,]", "", regex=True)
        .str.strip()
    )

    # Cast to float
    df[col] = pd.to_numeric(df[col], errors="coerce")

    null_after = df[col].isna().sum()
    logger.info(f"  '{col}': {null_after:,} values became NaN after numeric cast")

    # Flag records outside valid price range
    invalid_mask = (df[col] < PRICE_MIN) | (df[col] > PRICE_MAX)
    invalid_count = invalid_mask.sum()

    df[f"{col}_flag"] = np.where(invalid_mask, "INVALID_PRICE", "OK")

    logger.info(
        f"  '{col}': {invalid_count:,} records flagged as invalid price "
        f"(outside [{PRICE_MIN}, {PRICE_MAX}])"
    )

    log_decision(
        decision="Price Column Cleaning Strategy",
        options="1) Drop invalid prices entirely  2) Cap to bounds  3) Flag and keep",
        chosen="Flag invalid prices with a '_flag' column and keep them. "
               "Downstream analysis can filter on flag='OK'.",
        tradeoff="Retains data for auditing but requires analysts to filter. "
                 "Dropping would lose potentially salvageable records.",
    )

    return df


# ── 2. Date Parsing ────────────────────────────

def clean_dates(df: pd.DataFrame,
                date_cols: list,
                logger: logging.Logger) -> pd.DataFrame:
    """
    Parses and standardizes date columns to datetime dtype.
    Invalid dates are coerced to NaT and flagged.
    """
    for col in date_cols:
        if col not in df.columns:
            continue

        original_nulls = df[col].isna().sum()
        df[col] = pd.to_datetime(df[col], errors="coerce", infer_datetime_format=True)
        new_nulls = df[col].isna().sum()
        newly_invalid = new_nulls - original_nulls

        logger.info(
            f"  Date column '{col}': parsed OK | "
            f"{newly_invalid:,} newly invalid dates set to NaT"
        )

    log_decision(
        decision="Date Parsing Strategy",
        options="1) Drop rows with invalid dates  2) Coerce to NaT  3) Use sentinel string 'UNKNOWN'",
        chosen="Coerce invalid dates to NaT using pandas errors='coerce'. "
               "This preserves rows while marking bad values explicitly.",
        tradeoff="NaT values must be handled in time-series analysis. "
                 "But dropping rows would reduce dataset size unnecessarily.",
    )

    return df


# ── 3. Room Type Normalization ─────────────────

def normalize_room_type(df: pd.DataFrame,
                         logger: logging.Logger) -> pd.DataFrame:
    """
    Normalizes the room_type column into consistent categories.
    """
    if "room_type" not in df.columns:
        return df

    before = df["room_type"].nunique()
    df["room_type"] = (
        df["room_type"]
        .str.strip()
        .str.lower()
        .map(ROOM_TYPE_MAP)
        .fillna("Other")
    )
    after = df["room_type"].nunique()

    logger.info(
        f"  room_type: {before} unique values → {after} normalized categories"
    )
    logger.info(f"  room_type distribution:\n{df['room_type'].value_counts().to_string()}")

    log_decision(
        decision="Room Type Normalization",
        options="1) Keep raw strings  2) Map to standard categories  3) Drop column",
        chosen="Map all variants to 4 standard categories: "
               "Entire Home/Apt, Private Room, Shared Room, Hotel Room.",
        tradeoff="Some nuance is lost (e.g. 'Hotel Room' vs 'Room in Hotel') "
                 "but gains consistency for grouping and visualisation.",
    )

    return df


# ── 4. Property Type Normalization ────────────

def normalize_property_type(df: pd.DataFrame,
                              logger: logging.Logger) -> pd.DataFrame:
    """
    Collapses the long tail of property types into broader categories.
    """
    if "property_type" not in df.columns:
        return df

    before = df["property_type"].nunique()

    df["property_type_raw"] = df["property_type"].copy()  # keep original
    df["property_type"] = (
        df["property_type"]
        .str.strip()
        .str.lower()
        .map(PROPERTY_TYPE_MAP)
        .fillna("Other")
    )
    after = df["property_type"].nunique()

    logger.info(
        f"  property_type: {before} unique values → {after} normalized categories"
    )

    log_decision(
        decision="Property Type Normalization",
        options="1) Keep all raw values (100+ categories)  "
                "2) Map to broad groups  3) Drop rare categories (<1%)",
        chosen="Map to broad groups using a lookup dictionary. "
               "Preserve original in 'property_type_raw' column.",
        tradeoff="Detail lost for niche property types. "
                 "But 100+ categories are unanalysable without grouping.",
    )

    return df


# ── 5. Missing Value Handling ─────────────────

def handle_missing_values(df: pd.DataFrame,
                            logger: logging.Logger) -> pd.DataFrame:
    """
    Applies appropriate missing value strategies per column type:
    - High-null columns (>70%): fill with sentinel 'UNKNOWN' or -1
    - Numeric columns: median imputation
    - Categorical columns: mode imputation or 'UNKNOWN'
    - Critical columns (price, lat, lon): flag rows as invalid
    """
    total_rows = len(df)
    imputation_log = []

    for col in df.columns:
        null_count = df[col].isna().sum()
        if null_count == 0:
            continue

        null_rate = null_count / total_rows

        # High-null columns: use sentinel
        if null_rate > 0.70:
            if df[col].dtype == object:
                df[col] = df[col].fillna("UNKNOWN")
                imputation_log.append((col, "sentinel: UNKNOWN", f"{null_rate:.0%} nulls"))
            else:
                df[col] = df[col].fillna(-1)
                imputation_log.append((col, "sentinel: -1", f"{null_rate:.0%} nulls"))

        # Numeric columns with moderate nulls: median imputation
        elif df[col].dtype in [np.float64, np.int64, float, int]:
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            imputation_log.append((col, f"median: {median_val:.2f}", f"{null_rate:.0%} nulls"))

        # Categorical with moderate nulls: mode or UNKNOWN
        elif df[col].dtype == object:
            if null_rate < 0.30:
                mode_val = df[col].mode()
                fill_val = mode_val[0] if len(mode_val) > 0 else "UNKNOWN"
                df[col] = df[col].fillna(fill_val)
                imputation_log.append((col, f"mode: {fill_val}", f"{null_rate:.0%} nulls"))
            else:
                df[col] = df[col].fillna("UNKNOWN")
                imputation_log.append((col, "sentinel: UNKNOWN", f"{null_rate:.0%} nulls"))

    # Log all imputation decisions
    for col, strategy, note in imputation_log:
        logger.info(f"  Missing value → '{col}': {strategy} ({note})")

    log_decision(
        decision="Missing Value Strategy",
        options="1) Drop rows with any nulls  2) Global mean/median  "
                "3) Column-specific strategy  4) Leave as NaN",
        chosen="Column-specific strategy: sentinel for high-null (>70%) columns, "
               "median for numeric, mode for low-null categoricals.",
        tradeoff="More complex than a single strategy but more statistically honest. "
                 "Median is robust to outliers vs mean.",
    )

    return df


# ── 6. Geographic Standardization ─────────────

def clean_geographic_fields(df: pd.DataFrame,
                              logger: logging.Logger) -> pd.DataFrame:
    """
    Standardizes geographic fields:
    - Validates lat/lon are within Bangkok bounds
    - Standardizes neighbourhood name casing
    - Rounds coordinates to 6 decimal places
    """

    # Validate coordinates
    if "latitude" in df.columns and "longitude" in df.columns:
        df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
        df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")

        invalid_geo = (
            (df["latitude"] < BANGKOK_LAT[0]) | (df["latitude"] > BANGKOK_LAT[1]) |
            (df["longitude"] < BANGKOK_LON[0]) | (df["longitude"] > BANGKOK_LON[1]) |
            df["latitude"].isna() | df["longitude"].isna()
        )
        invalid_count = invalid_geo.sum()
        df["geo_valid"] = np.where(invalid_geo, False, True)

        # Round coordinates
        df["latitude"] = df["latitude"].round(6)
        df["longitude"] = df["longitude"].round(6)

        logger.info(f"  Coordinates: {invalid_count:,} records outside Bangkok bounds → flagged as geo_valid=False")

    # Standardize neighbourhood name
    for col in ["neighbourhood", "neighbourhood_cleansed", "neighbourhood_group_cleansed"]:
        if col in df.columns:
            df[col] = (
                df[col]
                .astype(str)
                .str.strip()
                .str.title()
                .replace("Nan", np.nan)
            )
            logger.info(f"  '{col}': standardized to title case")

    log_decision(
        decision="Geographic Standardization",
        options="1) Drop invalid coordinates  2) Flag them  3) Attempt correction",
        chosen="Flag records with out-of-bounds coordinates using 'geo_valid' column. "
               "Do not drop — they may be data entry errors worth auditing.",
        tradeoff="Invalid coordinates remain in dataset but are clearly marked. "
                 "Spatial analysis should filter on geo_valid=True.",
    )

    return df


# ── 7. Validation Rule Enforcement ────────────

def enforce_validation_rules(df: pd.DataFrame,
                               logger: logging.Logger) -> pd.DataFrame:
    """
    Adds a 'record_valid' column summarising overall row quality.
    A record is invalid if:
      - price is flagged as INVALID_PRICE
      - geo_valid is False
      - id is null
    """
    conditions = []

    if "price_flag" in df.columns:
        conditions.append(df["price_flag"] == "INVALID_PRICE")

    if "geo_valid" in df.columns:
        conditions.append(df["geo_valid"] == False)

    if "id" in df.columns:
        conditions.append(df["id"].isna())

    if conditions:
        combined_invalid = conditions[0]
        for cond in conditions[1:]:
            combined_invalid = combined_invalid | cond

        df["record_valid"] = np.where(combined_invalid, False, True)

        invalid_count = (~df["record_valid"]).sum()
        valid_count = df["record_valid"].sum()

        logger.info(f"  Record validation: {valid_count:,} valid | {invalid_count:,} flagged invalid")
    else:
        df["record_valid"] = True
        logger.info("  No validation conditions applied — all records marked valid")

    return df


# ── 8. Calendar-Specific Cleaning ─────────────

def clean_calendar(df: pd.DataFrame,
                    logger: logging.Logger) -> pd.DataFrame:
    """
    Calendar-specific cleaning:
    - Parse 'date' column
    - Convert 'available' (t/f) to boolean
    - Clean price column
    - Add day_of_week and is_weekend features
    """
    logger.info("  Applying calendar-specific cleaning...")

    # Date
    if "date" in df.columns:
        df = clean_dates(df, ["date"], logger)
        df["day_of_week"] = df["date"].dt.day_name()
        df["is_weekend"] = df["date"].dt.dayofweek >= 5
        df["month"] = df["date"].dt.month
        df["year"] = df["date"].dt.year

    # Available flag: 't' → True, 'f' → False
    if "available" in df.columns:
        df["available"] = df["available"].map({"t": True, "f": False})
        logger.info(
            f"  'available': {df['available'].sum():,} available days | "
            f"{(~df['available']).sum():,} unavailable"
        )

    # Price
    if "price" in df.columns:
        df = clean_price(df, "price", logger)

    # adjusted_price
    if "adjusted_price" in df.columns:
        df = clean_price(df, "adjusted_price", logger)

    return df


# ─────────────────────────────────────────────
# MAIN CLEANING ORCHESTRATOR
# ─────────────────────────────────────────────

def clean_all(datasets: dict, logger: logging.Logger) -> dict:
    """
    Applies all cleaning steps to each dataset.
    Returns a dict of cleaned DataFrames.
    """
    cleaned = {}

    # ── Clean listings_detailed (primary analysis table) ──
    if "listings_detailed" in datasets:
        logger.info("\n" + "=" * 60)
        logger.info("Cleaning: listings_detailed")
        logger.info("=" * 60)

        df = datasets["listings_detailed"].copy()
        original_shape = df.shape

        df = clean_price(df, "price", logger)
        df = clean_dates(df, ["last_scraped", "host_since", "first_review", "last_review"], logger)
        df = normalize_room_type(df, logger)
        df = normalize_property_type(df, logger)
        df = clean_geographic_fields(df, logger)
        df = handle_missing_values(df, logger)
        df = enforce_validation_rules(df, logger)

        # Derived fields
        if "host_since" in df.columns:
            df["host_tenure_years"] = (
                (pd.Timestamp.now() - df["host_since"]).dt.days / 365.25
            ).round(2)
            logger.info("  Derived: host_tenure_years")

        if "price" in df.columns and "bedrooms" in df.columns:
            df["price_per_bedroom"] = (
                df["price"] / df["bedrooms"].replace(0, np.nan)
            ).round(2)
            logger.info("  Derived: price_per_bedroom")

        logger.info(f"\n  listings_detailed: {original_shape} → {df.shape}")
        cleaned["listings_detailed"] = df

    # ── Clean listings_core ──
    if "listings_core" in datasets:
        logger.info("\n" + "=" * 60)
        logger.info("Cleaning: listings_core")
        logger.info("=" * 60)

        df = datasets["listings_core"].copy()
        original_shape = df.shape

        df = clean_price(df, "price", logger)
        df = normalize_room_type(df, logger)
        df = clean_geographic_fields(df, logger)
        df = handle_missing_values(df, logger)
        df = enforce_validation_rules(df, logger)

        logger.info(f"\n  listings_core: {original_shape} → {df.shape}")
        cleaned["listings_core"] = df

    # ── Clean calendar ──
    if "calendar" in datasets:
        logger.info("\n" + "=" * 60)
        logger.info("Cleaning: calendar")
        logger.info("=" * 60)

        df = datasets["calendar"].copy()
        original_shape = df.shape

        df = clean_calendar(df, logger)

        logger.info(f"\n  calendar: {original_shape} → {df.shape}")
        cleaned["calendar"] = df

    # ── Clean reviews ──
    if "reviews_full" in datasets:
        logger.info("\n" + "=" * 60)
        logger.info("Cleaning: reviews_full")
        logger.info("=" * 60)

        df = datasets["reviews_full"].copy()
        original_shape = df.shape

        df = clean_dates(df, ["date"], logger)
        df["comments"] = df["comments"].fillna("").astype(str).str.strip()

        logger.info(f"\n  reviews_full: {original_shape} → {df.shape}")
        cleaned["reviews_full"] = df

    if "reviews_summary" in datasets:
        df = datasets["reviews_summary"].copy()
        cleaned["reviews_summary"] = df

    if "neighbourhoods" in datasets:
        df = datasets["neighbourhoods"].copy()
        if "neighbourhood" in df.columns:
            df["neighbourhood"] = df["neighbourhood"].str.strip().str.title()
        cleaned["neighbourhoods"] = df

    return cleaned


# ─────────────────────────────────────────────
# SAVE CLEANED DATA
# ─────────────────────────────────────────────

def save_cleaned(cleaned: dict, logger: logging.Logger):
    """
    Saves all cleaned DataFrames to data/cleaned/ as CSV files.
    """
    logger.info("\n" + "=" * 60)
    logger.info("Saving cleaned datasets to data/cleaned/")
    logger.info("=" * 60)

    for name, df in cleaned.items():
        if isinstance(df, pd.DataFrame):
            out_path = CLEANED_DIR / f"{name}_cleaned.csv"
            df.to_csv(out_path, index=False, encoding="utf-8")
            size_mb = out_path.stat().st_size / (1024 * 1024)
            logger.info(f"  ✔  {name}_cleaned.csv ({df.shape[0]:,} rows × {df.shape[1]} cols | {size_mb:.2f} MB)")

    logger.info("\n✅ All cleaned files saved.")


# ─────────────────────────────────────────────
# CLEANING SUMMARY REPORT
# ─────────────────────────────────────────────

def write_cleaning_summary(cleaned: dict, logger: logging.Logger):
    """
    Writes a brief cleaning summary to reports/cleaning_summary.md
    """
    lines = [
        "# Cleaning Summary Report",
        "",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**City:** Bangkok, Thailand  ",
        "",
        "---",
        "",
        "## Cleaned Datasets",
        "",
        "| Dataset | Rows | Columns | Valid Records | Invalid Records |",
        "|---------|------|---------|--------------|-----------------|",
    ]

    for name, df in cleaned.items():
        if not isinstance(df, pd.DataFrame):
            continue
        if "record_valid" in df.columns:
            valid = df["record_valid"].sum()
            invalid = (~df["record_valid"]).sum()
        else:
            valid = len(df)
            invalid = 0
        lines.append(
            f"| {name} | {len(df):,} | {len(df.columns)} | {valid:,} | {invalid:,} |"
        )

    lines += [
        "",
        "---",
        "",
        "## Cleaning Steps Applied",
        "",
        "| Step | Description |",
        "|------|-------------|",
        "| Price Cleaning | Removed $, commas; cast to float; flagged invalid prices |",
        "| Date Parsing | Parsed all date columns to datetime; coerced invalids to NaT |",
        "| Room Type Normalization | Mapped variants to 4 standard categories |",
        "| Property Type Normalization | Collapsed 100+ types to ~8 broad categories |",
        "| Missing Value Handling | Sentinel for high-null cols; median/mode imputation |",
        "| Geographic Standardization | Validated lat/lon bounds; title-cased neighbourhoods |",
        "| Record Validation | Added record_valid flag summarizing row quality |",
        "| Calendar Cleaning | Parsed dates; converted t/f to boolean; added weekend flag |",
        "| Derived Fields | host_tenure_years, price_per_bedroom, day_of_week, is_weekend |",
        "",
        "---",
        "",
        "*Generated by pipeline/clean.py — Expernetic Assessment*",
    ]

    out_path = REPORTS_DIR / "cleaning_summary.md"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    logger.info(f"✅ Cleaning summary saved to: {out_path}")


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    logger = setup_logger()

    logger.info("╔══════════════════════════════════════════════════════╗")
    logger.info("║   Expernetic Assessment — Data Cleaning Pipeline     ║")
    logger.info("║   City: Bangkok, Thailand                            ║")
    logger.info("╚══════════════════════════════════════════════════════╝")

    # Load raw data
    datasets = ingest_all(logger, nrows=None)

    # Clean all datasets
    cleaned = clean_all(datasets, logger)

    # Save cleaned files
    save_cleaned(cleaned, logger)

    # Write cleaning summary report
    write_cleaning_summary(cleaned, logger)

    # Write decision log
    write_decision_log()

    logger.info("\nNext step: Run pipeline/enrich.py to join and enrich datasets.")