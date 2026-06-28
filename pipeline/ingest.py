"""
ingest.py
---------
Ingestion pipeline for Inside Airbnb dataset.
Loads all raw city data files, validates them, and prepares
DataFrames for downstream profiling and cleaning.

Author: Imasha
Assignment: Expernetic Data Engineer Intern - Technical Assessment
City: Bangkok, Thailand
"""

import os
import gzip
import logging
import pandas as pd
from datetime import datetime
from pathlib import Path

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

RAW_DIR = Path("data/raw")
CLEANED_DIR = Path("data/cleaned")
LOG_DIR = Path("reports")

# Expected files and their descriptions
EXPECTED_FILES = {
    "listings.csv.gz":          "Core listings (price, location, host info)",
    "listings.csv":             "Detailed listings with full metadata",
    "calendar.csv.gz":          "Daily availability & price per listing (365 days)",
    "reviews.csv.gz":           "Guest review text with dates",
    "reviews.csv":              "Aggregated review metrics per listing",
    "neighbourhoods.csv":       "Neighbourhood names and groupings",
    "neighbourhoods.geojson":   "GeoJSON polygon data for neighbourhood boundaries",
}


# ─────────────────────────────────────────────
# LOGGING SETUP
# ─────────────────────────────────────────────

def setup_logger() -> logging.Logger:
    """
    Sets up a logger that writes to both console and a log file.
    Log file is saved to reports/ with a timestamp.
    """
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = LOG_DIR / f"ingestion_{timestamp}.log"

    logger = logging.getLogger("airbnb_ingest")
    logger.setLevel(logging.DEBUG)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_format = logging.Formatter("%(asctime)s | %(levelname)-8s | %(message)s", "%H:%M:%S")
    console_handler.setFormatter(console_format)

    # File handler
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_format = logging.Formatter("%(asctime)s | %(levelname)-8s | %(message)s")
    file_handler.setFormatter(file_format)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    logger.info(f"Logger initialized. Log file: {log_file}")
    return logger


# ─────────────────────────────────────────────
# FILE VALIDATION
# ─────────────────────────────────────────────

def validate_raw_files(logger: logging.Logger) -> dict:
    """
    Checks which expected files are present in data/raw/.
    Returns a dict: {filename: True/False}
    """
    logger.info("=" * 60)
    logger.info("STEP 1: Validating raw files in data/raw/")
    logger.info("=" * 60)

    status = {}
    missing = []

    for filename, description in EXPECTED_FILES.items():
        filepath = RAW_DIR / filename
        exists = filepath.exists()
        status[filename] = exists

        if exists:
            size_mb = filepath.stat().st_size / (1024 * 1024)
            logger.info(f"  ✔  {filename:<30} ({size_mb:.2f} MB) — {description}")
        else:
            logger.warning(f"  ✘  {filename:<30} NOT FOUND — {description}")
            missing.append(filename)

    if missing:
        logger.warning(f"\n  {len(missing)} file(s) missing. Pipeline will skip them.")
    else:
        logger.info("\n  All expected files found.")

    return status


# ─────────────────────────────────────────────
# FILE LOADERS
# ─────────────────────────────────────────────

def load_csv_gz(filepath: Path, logger: logging.Logger, nrows=None) -> pd.DataFrame:
    """
    Loads a .csv.gz compressed file into a DataFrame.
    nrows: optionally limit rows for testing.
    """
    try:
        df = pd.read_csv(filepath, compression="gzip", low_memory=False, nrows=nrows)
        logger.info(f"  Loaded {filepath.name}: {df.shape[0]:,} rows × {df.shape[1]} columns")
        return df
    except Exception as e:
        logger.error(f"  Failed to load {filepath.name}: {e}")
        return pd.DataFrame()


def load_csv(filepath: Path, logger: logging.Logger, nrows=None) -> pd.DataFrame:
    """
    Loads a plain .csv file into a DataFrame.
    """
    try:
        df = pd.read_csv(filepath, low_memory=False, nrows=nrows)
        logger.info(f"  Loaded {filepath.name}: {df.shape[0]:,} rows × {df.shape[1]} columns")
        return df
    except Exception as e:
        logger.error(f"  Failed to load {filepath.name}: {e}")
        return pd.DataFrame()


def load_geojson(filepath: Path, logger: logging.Logger):
    """
    Loads a GeoJSON file. Returns raw dict (no geopandas needed at this stage).
    """
    try:
        import json
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        feature_count = len(data.get("features", []))
        logger.info(f"  Loaded {filepath.name}: {feature_count} neighbourhood features")
        return data
    except Exception as e:
        logger.error(f"  Failed to load {filepath.name}: {e}")
        return {}


# ─────────────────────────────────────────────
# MAIN INGESTION FUNCTION
# ─────────────────────────────────────────────

def ingest_all(logger: logging.Logger, nrows=None) -> dict:
    """
    Orchestrates ingestion of all available files.

    Parameters:
        nrows: int or None. Set to e.g. 10000 for quick testing.

    Returns:
        dict of {dataset_name: DataFrame or dict}
    """
    logger.info("=" * 60)
    logger.info("STEP 2: Ingesting all available files")
    logger.info("=" * 60)

    datasets = {}
    file_status = validate_raw_files(logger)

    # --- listings (core) ---
    if file_status.get("listings.csv.gz"):
        logger.info("\nLoading: listings.csv.gz (core listings)")
        datasets["listings_core"] = load_csv_gz(RAW_DIR / "listings.csv.gz", logger, nrows)

    # --- listings (detailed) ---
    if file_status.get("listings.csv"):
        logger.info("\nLoading: listings.csv (detailed listings)")
        datasets["listings_detailed"] = load_csv(RAW_DIR / "listings.csv", logger, nrows)

    # --- calendar ---
    if file_status.get("calendar.csv.gz"):
        logger.info("\nLoading: calendar.csv.gz (availability & pricing)")
        datasets["calendar"] = load_csv_gz(RAW_DIR / "calendar.csv.gz", logger, nrows)

    # --- reviews (full text) ---
    if file_status.get("reviews.csv.gz"):
        logger.info("\nLoading: reviews.csv.gz (review text)")
        datasets["reviews_full"] = load_csv_gz(RAW_DIR / "reviews.csv.gz", logger, nrows)

    # --- reviews (summary) ---
    if file_status.get("reviews.csv"):
        logger.info("\nLoading: reviews.csv (review summary)")
        datasets["reviews_summary"] = load_csv(RAW_DIR / "reviews.csv", logger, nrows)

    # --- neighbourhoods ---
    if file_status.get("neighbourhoods.csv"):
        logger.info("\nLoading: neighbourhoods.csv")
        datasets["neighbourhoods"] = load_csv(RAW_DIR / "neighbourhoods.csv", logger)

    # --- geojson ---
    if file_status.get("neighbourhoods.geojson"):
        logger.info("\nLoading: neighbourhoods.geojson")
        datasets["neighbourhoods_geo"] = load_geojson(RAW_DIR / "neighbourhoods.geojson", logger)

    logger.info("\n" + "=" * 60)
    logger.info(f"Ingestion complete. {len(datasets)} dataset(s) loaded.")
    logger.info("=" * 60)

    return datasets


# ─────────────────────────────────────────────
# INGESTION SUMMARY REPORT
# ─────────────────────────────────────────────

def print_ingestion_summary(datasets: dict, logger: logging.Logger):
    """
    Prints a clean summary table of all ingested datasets.
    """
    logger.info("\n" + "=" * 60)
    logger.info("INGESTION SUMMARY")
    logger.info("=" * 60)
    logger.info(f"  {'Dataset':<25} {'Rows':>10} {'Columns':>10}")
    logger.info(f"  {'-'*25} {'-'*10} {'-'*10}")

    for name, data in datasets.items():
        if isinstance(data, pd.DataFrame):
            logger.info(f"  {name:<25} {data.shape[0]:>10,} {data.shape[1]:>10}")
        elif isinstance(data, dict):
            features = len(data.get("features", []))
            logger.info(f"  {name:<25} {'(GeoJSON)':>10} {features:>9} features")

    logger.info("=" * 60)


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    # Set up directories
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    CLEANED_DIR.mkdir(parents=True, exist_ok=True)

    # Initialize logger
    logger = setup_logger()

    logger.info("╔══════════════════════════════════════════════════════╗")
    logger.info("║   Expernetic Assessment — Airbnb Ingestion Pipeline  ║")
    logger.info("║   City: Bangkok, Thailand                            ║")
    logger.info("╚══════════════════════════════════════════════════════╝")

    # Run ingestion
    # TIP: Change nrows=10000 for quick testing, nrows=None for full data
    datasets = ingest_all(logger, nrows=None)

    # Print summary
    print_ingestion_summary(datasets, logger)

    logger.info("\nNext step: Run pipeline/profile.py to generate data quality report.")