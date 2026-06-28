"""
load_to_duckdb.py
-----------------
Loads cleaned master data into DuckDB star schema.
Populates all dimension and fact tables from master_listings.csv.

Author: Imasha
Assignment: Expernetic Data Engineer Intern - Technical Assessment
City: Bangkok, Thailand
"""

import duckdb
import pandas as pd
import numpy as np
import logging
from pathlib import Path
from datetime import datetime

import sys
sys.path.append(str(Path(__file__).parent))
from ingest import setup_logger

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

DB_PATH      = Path("database/airbnb.duckdb")
SCHEMA_FILE  = Path("sql/schema.sql")
CLEANED_DIR  = Path("data/cleaned")
REPORTS_DIR  = Path("reports")

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def safe_int(val):
    try:
        if pd.isna(val):
            return None
        return int(val)
    except:
        return None

def safe_float(val):
    try:
        if pd.isna(val):
            return None
        return float(val)
    except:
        return None

def safe_bool(val):
    if pd.isna(val) if not isinstance(val, bool) else False:
        return None
    if isinstance(val, bool):
        return val
    if str(val).lower() in ("t", "true", "1", "yes"):
        return True
    if str(val).lower() in ("f", "false", "0", "no"):
        return False
    return None

def safe_str(val, max_len=None):
    if pd.isna(val) if not isinstance(val, str) else False:
        return None
    s = str(val).strip()
    if max_len:
        s = s[:max_len]
    return s if s not in ("", "nan", "UNKNOWN") else None

def date_to_key(d):
    """Convert a date to YYYYMMDD integer key."""
    try:
        if pd.isna(d):
            return None
        return int(pd.Timestamp(d).strftime("%Y%m%d"))
    except:
        return None


# ─────────────────────────────────────────────
# SCHEMA CREATION
# ─────────────────────────────────────────────

def create_schema(con, logger):
    """Executes schema.sql to create all tables."""
    logger.info("Creating star schema from sql/schema.sql ...")
    sql = SCHEMA_FILE.read_text(encoding="utf-8")

    # DuckDB executes multi-statement SQL via executescript
    con.executemany("", [])  # warm up
    for statement in sql.split(";"):
        stmt = statement.strip()
        if stmt:
            try:
                con.execute(stmt)
            except Exception as e:
                # Skip harmless errors (e.g. INSERT already handled)
                if "already exists" not in str(e).lower():
                    logger.debug(f"  SQL note: {e}")

    logger.info("  ✔  Schema created")


# ─────────────────────────────────────────────
# DIMENSION LOADERS
# ─────────────────────────────────────────────

def load_dim_host(con, df, logger):
    """
    Populates dim_host from master_listings.
    One row per unique host_id.
    Assigns surrogate host_key.
    """
    logger.info("\nLoading dim_host ...")

    host_cols = [
        "host_id", "host_name", "host_since",
        "host_is_superhost", "host_response_rate",
        "host_response_time", "host_is_commercial",
        "host_tenure_years",
    ]

    # Find which cols exist
    available = [c for c in host_cols if c in df.columns]
    hosts = df[available].drop_duplicates(subset=["host_id"]).copy()
    hosts = hosts[hosts["host_id"].notna()]
    hosts = hosts.reset_index(drop=True)
    hosts["host_key"] = hosts.index + 1  # surrogate key

    # Add calculated_host_listings_count if available
    if "calculated_host_listings_count" in df.columns:
        count_map = (
            df.groupby("host_id")["calculated_host_listings_count"]
            .first()
            .reset_index()
            .rename(columns={"calculated_host_listings_count": "host_listings_count"})
        )
        hosts = hosts.merge(count_map, on="host_id", how="left")

    if "host_identity_verified" in df.columns:
        hosts["host_identity_verified"] = df.groupby("host_id")["host_identity_verified"].first().values[:len(hosts)]

    inserted = 0
    for _, row in hosts.iterrows():
        try:
            con.execute("""
                INSERT INTO dim_host (
                    host_key, host_id, host_name, host_since,
                    host_tenure_years, host_is_superhost,
                    host_response_rate, host_response_time,
                    host_is_commercial, host_listings_count,
                    host_identity_verified
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                safe_int(row.get("host_key")),
                safe_int(row.get("host_id")),
                safe_str(row.get("host_name"), 200),
                row.get("host_since") if not pd.isna(row.get("host_since", float("nan"))) else None,
                safe_float(row.get("host_tenure_years")),
                safe_bool(row.get("host_is_superhost")),
                safe_str(row.get("host_response_rate")),
                safe_str(row.get("host_response_time")),
                safe_bool(row.get("host_is_commercial")),
                safe_int(row.get("host_listings_count")),
                safe_bool(row.get("host_identity_verified")),
            ])
            inserted += 1
        except Exception as e:
            logger.debug(f"  dim_host insert error: {e}")

    logger.info(f"  ✔  dim_host: {inserted:,} hosts loaded")
    return hosts[["host_id", "host_key"]]  # return mapping for fact table


def load_dim_location(con, df, logger):
    """
    Populates dim_location from master_listings.
    One row per unique neighbourhood_cleansed.
    """
    logger.info("\nLoading dim_location ...")

    neighbourhood_col = None
    for col in ["neighbourhood_cleansed", "neighbourhood"]:
        if col in df.columns:
            neighbourhood_col = col
            break

    if neighbourhood_col is None:
        logger.warning("  No neighbourhood column found — skipping dim_location")
        return pd.DataFrame()

    agg_cols = [
        "listing_density", "median_price_neighbourhood",
        "avg_price_neighbourhood", "avg_review_score_neighbourhood",
        "avg_occupancy_neighbourhood", "pct_entire_home_neighbourhood",
    ]

    loc_cols = [neighbourhood_col, "latitude", "longitude"]
    if "neighbourhood_group_cleansed" in df.columns:
        loc_cols.append("neighbourhood_group_cleansed")
    loc_cols += [c for c in agg_cols if c in df.columns]

    locations = (
        df[loc_cols]
        .drop_duplicates(subset=[neighbourhood_col])
        .reset_index(drop=True)
    )
    locations["location_key"] = locations.index + 1

    inserted = 0
    for _, row in locations.iterrows():
        try:
            con.execute("""
                INSERT INTO dim_location (
                    location_key, neighbourhood_cleansed,
                    neighbourhood_group_cleansed,
                    latitude, longitude,
                    listing_density, median_price_neighbourhood,
                    avg_price_neighbourhood,
                    avg_review_score_neighbourhood,
                    avg_occupancy_neighbourhood,
                    pct_entire_home_neighbourhood
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                safe_int(row.get("location_key")),
                safe_str(row.get(neighbourhood_col)),
                safe_str(row.get("neighbourhood_group_cleansed")),
                safe_float(row.get("latitude")),
                safe_float(row.get("longitude")),
                safe_int(row.get("listing_density")),
                safe_float(row.get("median_price_neighbourhood")),
                safe_float(row.get("avg_price_neighbourhood")),
                safe_float(row.get("avg_review_score_neighbourhood")),
                safe_float(row.get("avg_occupancy_neighbourhood")),
                safe_float(row.get("pct_entire_home_neighbourhood")),
            ])
            inserted += 1
        except Exception as e:
            logger.debug(f"  dim_location insert error: {e}")

    logger.info(f"  ✔  dim_location: {inserted:,} locations loaded")
    return locations[[neighbourhood_col, "location_key"]]


def load_dim_room_property(con, logger):
    """
    dim_room and dim_property are pre-populated in schema.sql.
    This function just verifies and returns lookup maps.
    """
    logger.info("\nLoading dim_room / dim_property lookup maps ...")

    room_map = con.execute(
        "SELECT room_type, room_key FROM dim_room"
    ).df().set_index("room_type")["room_key"].to_dict()

    property_map = con.execute(
        "SELECT property_type, property_key FROM dim_property"
    ).df().set_index("property_type")["property_key"].to_dict()

    logger.info(f"  ✔  dim_room: {len(room_map)} types")
    logger.info(f"  ✔  dim_property: {len(property_map)} types")
    return room_map, property_map


def load_neighbourhood_aggregates(con, df, logger):
    """
    Loads pre-computed neighbourhood aggregates into
    the neighbourhood_aggregates summary table.
    """
    logger.info("\nLoading neighbourhood_aggregates ...")

    agg_path = CLEANED_DIR / "neighbourhood_aggregates.csv"
    if not agg_path.exists():
        logger.warning("  neighbourhood_aggregates.csv not found — skipping")
        return

    agg = pd.read_csv(agg_path)
    inserted = 0

    for _, row in agg.iterrows():
        try:
            con.execute("""
                INSERT OR REPLACE INTO neighbourhood_aggregates VALUES
                (?, ?, ?, ?, ?, ?, ?)
            """, [
                safe_str(row.get("neighbourhood_name")),
                safe_int(row.get("listing_density")),
                safe_float(row.get("median_price_neighbourhood")),
                safe_float(row.get("avg_price_neighbourhood")),
                safe_float(row.get("avg_review_score_neighbourhood")),
                safe_float(row.get("avg_occupancy_neighbourhood")),
                safe_float(row.get("pct_entire_home_neighbourhood")),
            ])
            inserted += 1
        except Exception as e:
            logger.debug(f"  neighbourhood_agg insert error: {e}")

    logger.info(f"  ✔  neighbourhood_aggregates: {inserted:,} rows")


# ─────────────────────────────────────────────
# FACT TABLE LOADER
# ─────────────────────────────────────────────

def load_fact_listings(
        con, df,
        host_map, location_map,
        room_map, property_map,
        logger):
    """
    Populates fact_listings — the central fact table.
    Resolves surrogate keys for all dimensions.
    """
    logger.info("\nLoading fact_listings ...")

    # Build host_id → host_key lookup
    host_lookup = host_map.set_index("host_id")["host_key"].to_dict()

    # Build neighbourhood → location_key lookup
    neighbourhood_col = None
    for col in ["neighbourhood_cleansed", "neighbourhood"]:
        if col in df.columns:
            neighbourhood_col = col
            break

    loc_lookup = {}
    if neighbourhood_col is not None and not location_map.empty:
        loc_lookup = (
            location_map
            .set_index(neighbourhood_col)["location_key"]
            .to_dict()
        )

    inserted = 0
    skipped  = 0

    for i, row in enumerate(df.itertuples(index=False), 1):

        # Resolve surrogate keys
        host_key = host_lookup.get(getattr(row, "host_id", None))
        neighbourhood = getattr(row, neighbourhood_col, None) \
            if neighbourhood_col else None
        location_key = loc_lookup.get(neighbourhood)

        room_type    = getattr(row, "room_type", "Other")
        property_type = getattr(row, "property_type", "Other")
        room_key     = room_map.get(room_type, 5)       # 5 = Other
        property_key = property_map.get(property_type, 8) # 8 = Other

        last_scraped = getattr(row, "last_scraped", None)
        date_key = date_to_key(last_scraped)

        try:
            con.execute("""
                INSERT INTO fact_listings (
                    listing_key, listing_id,
                    host_key, location_key, room_key, property_key,
                    last_scraped_date_key,
                    listing_name, accommodates, bedrooms, beds,
                    bathrooms, minimum_nights, maximum_nights,
                    price, price_per_bedroom, price_vs_neighbourhood_pct,
                    avg_price_calendar, avg_price_weekend, avg_price_weekday,
                    weekend_price_premium_pct,
                    availability_30, availability_60,
                    availability_90, availability_365,
                    occupancy_rate, peak_price_month,
                    number_of_reviews, number_of_reviews_ltm,
                    review_scores_rating, review_scores_accuracy,
                    review_scores_cleanliness, review_scores_checkin,
                    review_scores_communication, review_scores_location,
                    review_scores_value, reviews_per_month,
                    review_frequency,
                    estimated_annual_revenue, revenue_per_available_day,
                    host_tenure_years, host_is_commercial,
                    record_valid, price_flag, geo_valid
                ) VALUES (
                    ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,
                    ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
                )
            """, [
                i,
                safe_int(getattr(row, "id", None)),
                safe_int(host_key),
                safe_int(location_key),
                safe_int(room_key),
                safe_int(property_key),
                safe_int(date_key),
                safe_str(getattr(row, "name", None), 500),
                safe_int(getattr(row, "accommodates", None)),
                safe_int(getattr(row, "bedrooms", None)),
                safe_int(getattr(row, "beds", None)),
                safe_float(getattr(row, "bathrooms", None)),
                safe_int(getattr(row, "minimum_nights", None)),
                safe_int(getattr(row, "maximum_nights", None)),
                safe_float(getattr(row, "price", None)),
                safe_float(getattr(row, "price_per_bedroom", None)),
                safe_float(getattr(row, "price_vs_neighbourhood_pct", None)),
                safe_float(getattr(row, "avg_price_calendar", None)),
                safe_float(getattr(row, "avg_price_weekend", None)),
                safe_float(getattr(row, "avg_price_weekday", None)),
                safe_float(getattr(row, "weekend_price_premium_pct", None)),
                safe_int(getattr(row, "availability_30", None)),
                safe_int(getattr(row, "availability_60", None)),
                safe_int(getattr(row, "availability_90", None)),
                safe_int(getattr(row, "availability_365", None)),
                safe_float(getattr(row, "occupancy_rate", None)),
                safe_int(getattr(row, "peak_price_month", None)),
                safe_int(getattr(row, "number_of_reviews", None)),
                safe_int(getattr(row, "number_of_reviews_ltm", None)),
                safe_float(getattr(row, "review_scores_rating", None)),
                safe_float(getattr(row, "review_scores_accuracy", None)),
                safe_float(getattr(row, "review_scores_cleanliness", None)),
                safe_float(getattr(row, "review_scores_checkin", None)),
                safe_float(getattr(row, "review_scores_communication", None)),
                safe_float(getattr(row, "review_scores_location", None)),
                safe_float(getattr(row, "review_scores_value", None)),
                safe_float(getattr(row, "reviews_per_month", None)),
                safe_float(getattr(row, "review_frequency", None)),
                safe_float(getattr(row, "estimated_annual_revenue", None)),
                safe_float(getattr(row, "revenue_per_available_day", None)),
                safe_float(getattr(row, "host_tenure_years", None)),
                safe_bool(getattr(row, "host_is_commercial", None)),
                safe_bool(getattr(row, "record_valid", None)),
                safe_str(getattr(row, "price_flag", None)),
                safe_bool(getattr(row, "geo_valid", None)),
            ])
            inserted += 1
        except Exception as e:
            skipped += 1
            if skipped <= 5:
                logger.debug(f"  fact_listings insert error (row {i}): {e}")

    logger.info(f"  ✔  fact_listings: {inserted:,} rows inserted | {skipped:,} skipped")


# ─────────────────────────────────────────────
# ANALYTICAL QUERIES VERIFICATION
# ─────────────────────────────────────────────

def run_verification_queries(con, logger):
    """
    Runs quick sanity checks after loading.
    Confirms joins work and data is accessible.
    """
    logger.info("\n" + "=" * 60)
    logger.info("Verification Queries")
    logger.info("=" * 60)

    queries = {
        "Total listings in fact table": """
            SELECT COUNT(*) AS total FROM fact_listings
        """,
        "Listings by room type": """
            SELECT r.room_type, COUNT(*) AS listings, ROUND(AVG(f.price),2) AS avg_price
            FROM fact_listings f
            JOIN dim_room r ON f.room_key = r.room_key
            GROUP BY r.room_type
            ORDER BY listings DESC
        """,
        "Top 5 neighbourhoods by listing count": """
            SELECT l.neighbourhood_cleansed, COUNT(*) AS listings,
                   ROUND(AVG(f.price),2) AS avg_price,
                   ROUND(AVG(f.occupancy_rate)*100,1) AS avg_occupancy_pct
            FROM fact_listings f
            JOIN dim_location l ON f.location_key = l.location_key
            GROUP BY l.neighbourhood_cleansed
            ORDER BY listings DESC
            LIMIT 5
        """,
        "Superhost vs non-superhost avg price": """
            SELECT h.host_is_superhost,
                   COUNT(*) AS listings,
                   ROUND(AVG(f.price),2) AS avg_price,
                   ROUND(AVG(f.review_scores_rating),3) AS avg_rating
            FROM fact_listings f
            JOIN dim_host h ON f.host_key = h.host_key
            GROUP BY h.host_is_superhost
        """,
        "Revenue estimates by room type": """
            SELECT r.room_type,
                   ROUND(AVG(f.estimated_annual_revenue),2) AS avg_annual_revenue,
                   ROUND(AVG(f.occupancy_rate)*100,1) AS avg_occupancy_pct
            FROM fact_listings f
            JOIN dim_room r ON f.room_key = r.room_key
            WHERE f.estimated_annual_revenue IS NOT NULL
            GROUP BY r.room_type
            ORDER BY avg_annual_revenue DESC
        """,
    }

    for title, sql in queries.items():
        logger.info(f"\n  ── {title} ──")
        try:
            result = con.execute(sql).df()
            logger.info(f"\n{result.to_string(index=False)}")
        except Exception as e:
            logger.error(f"  Query failed: {e}")


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    logger = setup_logger()

    logger.info("╔══════════════════════════════════════════════════════╗")
    logger.info("║   Expernetic Assessment — DuckDB Star Schema Loader  ║")
    logger.info("║   City: Bangkok, Thailand                            ║")
    logger.info("╚══════════════════════════════════════════════════════╝")

    # Load master listings CSV
    master_path = CLEANED_DIR / "master_listings.csv"
    if not master_path.exists():
        logger.error(f"master_listings.csv not found at {master_path}")
        logger.error("Run pipeline/enrich.py first.")
        sys.exit(1)

    logger.info(f"\nLoading master_listings.csv ...")
    df = pd.read_csv(master_path, low_memory=False)
    logger.info(f"  {df.shape[0]:,} rows × {df.shape[1]} cols loaded")

    # Connect to DuckDB
    con = duckdb.connect(str(DB_PATH))
    logger.info(f"\nConnected to DuckDB: {DB_PATH}")

    # Create schema
    create_schema(con, logger)

    # Load dimensions
    host_map     = load_dim_host(con, df, logger)
    location_map = load_dim_location(con, df, logger)
    room_map, property_map = load_dim_room_property(con, logger)
    load_neighbourhood_aggregates(con, df, logger)

    # Load fact table
    load_fact_listings(
        con, df,
        host_map, location_map,
        room_map, property_map,
        logger
    )

    # Verify
    run_verification_queries(con, logger)

    con.close()
    logger.info(f"\n✅ DuckDB database saved to: {DB_PATH}")
    logger.info("\nNext step: Run sql/analytical_queries.sql for Section 3.4 analysis.")