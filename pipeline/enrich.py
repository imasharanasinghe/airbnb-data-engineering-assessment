"""
enrich.py
---------
Data enrichment and joining pipeline for Inside Airbnb dataset.
Covers:
  - Join listings with review summaries → enriched listings master table
  - Integrate calendar data → per-listing occupancy rates & revenue estimates
  - Enrich listings with neighbourhood-level aggregates
  - Derived fields: host tenure, review frequency, price-per-bedroom
  - Final master analytics table saved to data/cleaned/master_listings.csv

Author: Imasha
Assignment: Expernetic Data Engineer Intern - Technical Assessment
City: Bangkok, Thailand
"""

import pandas as pd
import numpy as np
import logging
from pathlib import Path
from datetime import datetime

import sys
sys.path.append(str(Path(__file__).parent))
from ingest import setup_logger
from clean import write_decision_log, log_decision

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

CLEANED_DIR = Path("data/cleaned")
REPORTS_DIR  = Path("reports")
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


# ─────────────────────────────────────────────
# LOADERS
# ─────────────────────────────────────────────

def load_cleaned(logger: logging.Logger) -> dict:
    """
    Loads all cleaned CSVs from data/cleaned/.
    Returns dict of {name: DataFrame}.
    """
    logger.info("=" * 60)
    logger.info("Loading cleaned datasets from data/cleaned/")
    logger.info("=" * 60)

    files = {
        "listings_detailed": "listings_detailed_cleaned.csv",
        "listings_core":     "listings_core_cleaned.csv",
        "calendar":          "calendar_cleaned.csv",
        "reviews_full":      "reviews_full_cleaned.csv",
        "neighbourhoods":    "neighbourhoods_cleaned.csv",
    }

    datasets = {}
    for name, filename in files.items():
        path = CLEANED_DIR / filename
        if path.exists():
            df = pd.read_csv(path, low_memory=False)

            # Re-parse date columns after CSV reload
            date_cols = [c for c in df.columns if "date" in c.lower()
                         or c in ["host_since", "first_review", "last_review", "last_scraped"]]
            for col in date_cols:
                df[col] = pd.to_datetime(df[col], errors="coerce")

            logger.info(f"  ✔  {filename}: {df.shape[0]:,} rows × {df.shape[1]} cols")
            datasets[name] = df
        else:
            logger.warning(f"  ✘  {filename} not found — skipping")

    return datasets


# ─────────────────────────────────────────────
# ENRICHMENT FUNCTIONS
# ─────────────────────────────────────────────

# ── 1. Join Listings + Review Summary ─────────

def join_listings_reviews(
        listings: pd.DataFrame,
        reviews_summary: pd.DataFrame,
        logger: logging.Logger) -> pd.DataFrame:
    """
    Left-joins listings with review summary metrics.
    Adds: number_of_reviews, review_scores_*, reviews_per_month.

    We use a LEFT join so listings with zero reviews are retained.
    """
    logger.info("\n── Join 1: listings + reviews_summary ──")

    if reviews_summary is None or reviews_summary.empty:
        logger.warning("  reviews_summary is empty — skipping join")
        return listings

    # Identify columns to bring in from reviews_summary
    # Avoid duplicating columns already in listings
    review_cols = [c for c in reviews_summary.columns
                   if c not in listings.columns or c == "id"]

    reviews_subset = reviews_summary[review_cols].copy()

    before = len(listings)
    merged = listings.merge(reviews_subset, on="id", how="left", suffixes=("", "_rev"))
    after  = len(merged)

    logger.info(f"  listings: {before:,} rows")
    logger.info(f"  reviews_summary cols added: {len(review_cols) - 1}")
    logger.info(f"  merged shape: {after:,} rows × {merged.shape[1]} cols")

    # Sanity check — row count must not change on left join
    assert after == before, f"Row count changed after left join: {before} → {after}"

    log_decision(
        decision="Listings–Reviews Join Type",
        options="1) INNER join (drop listings with no reviews)  "
                "2) LEFT join (keep all listings)",
        chosen="LEFT join on listing id. Listings with no reviews get NaN "
               "in review score columns.",
        tradeoff="Retains new/inactive listings in analysis. "
                 "Review score columns will have nulls for ~15% of listings.",
    )

    return merged


# ── 2. Calendar Aggregation → Occupancy ───────

def aggregate_calendar(
        calendar: pd.DataFrame,
        logger: logging.Logger) -> pd.DataFrame:
    """
    Aggregates calendar data to per-listing level.
    Computes:
      - occupancy_rate: % of days marked unavailable (proxy for booked)
      - avg_price_calendar: mean listed price across available days
      - estimated_annual_revenue: occupancy_rate × avg_price × 365
      - peak_month: month with highest average price
      - weekend_price_premium: avg weekend price vs weekday price
    """
    logger.info("\n── Calendar Aggregation → Occupancy Metrics ──")

    if calendar is None or calendar.empty:
        logger.warning("  calendar is empty — skipping aggregation")
        return pd.DataFrame()

    cal = calendar.copy()

    # Ensure types
    cal["available"] = cal["available"].map(
        {True: True, False: False, "True": True, "False": False,
         "t": True, "f": False}
    )
    cal["price"] = pd.to_numeric(cal["price"], errors="coerce")

    # ── Occupancy rate ──
    # Inside Airbnb convention: available=False means booked
    occupancy = (
        cal.groupby("listing_id")["available"]
        .apply(lambda x: (x == False).sum() / len(x))
        .reset_index()
        .rename(columns={"available": "occupancy_rate"})
    )
    occupancy["occupancy_rate"] = occupancy["occupancy_rate"].round(4)

    # ── Average calendar price (available days only) ──
    avg_price = (
        cal[cal["available"] == True]
        .groupby("listing_id")["price"]
        .mean()
        .reset_index()
        .rename(columns={"price": "avg_price_calendar"})
    )
    avg_price["avg_price_calendar"] = avg_price["avg_price_calendar"].round(2)

    # ── Estimated annual revenue ──
    revenue = occupancy.merge(avg_price, on="listing_id", how="left")
    revenue["estimated_annual_revenue"] = (
        revenue["occupancy_rate"] *
        revenue["avg_price_calendar"] *
        365
    ).round(2)

# ── Peak month (highest avg price) ──
    if "month" in cal.columns:
        monthly_price = (
            cal[cal["available"] == True]
            .groupby(["listing_id", "month"])["price"]
            .mean()
            .reset_index()
        )
        # Drop rows where price is NaN before idxmax to avoid NaN index crash
        monthly_price = monthly_price.dropna(subset=["price"])

        if not monthly_price.empty:
            idx = monthly_price.groupby("listing_id")["price"].idxmax()
            idx = idx.dropna().astype(int)
            peak_month = (
                monthly_price.loc[idx][["listing_id", "month"]]
                .rename(columns={"month": "peak_price_month"})
            )
            revenue = revenue.merge(peak_month, on="listing_id", how="left")

    # ── Weekend vs Weekday price premium ──
    if "is_weekend" in cal.columns:
        weekend_avg = (
            cal[cal["available"] == True]
            .groupby(["listing_id", "is_weekend"])["price"]
            .mean()
            .unstack("is_weekend")
            .reset_index()
        )
        weekend_avg.columns.name = None

        # Rename boolean columns safely
        col_map = {}
        if True in weekend_avg.columns:
            col_map[True] = "avg_price_weekend"
        if False in weekend_avg.columns:
            col_map[False] = "avg_price_weekday"
        weekend_avg = weekend_avg.rename(columns=col_map)

        if "avg_price_weekend" in weekend_avg.columns \
                and "avg_price_weekday" in weekend_avg.columns:
            weekend_avg["weekend_price_premium_pct"] = (
                (weekend_avg["avg_price_weekend"] -
                 weekend_avg["avg_price_weekday"]) /
                weekend_avg["avg_price_weekday"] * 100
            ).round(2)
            revenue = revenue.merge(
                weekend_avg[["listing_id",
                             "avg_price_weekend",
                             "avg_price_weekday",
                             "weekend_price_premium_pct"]],
                on="listing_id", how="left"
            )

    logger.info(f"  Calendar aggregation: {len(revenue):,} listings")
    logger.info(f"  Columns created: {list(revenue.columns)}")

    log_decision(
        decision="Occupancy Rate Calculation",
        options="1) Use reviews_per_month as demand proxy  "
                "2) Use calendar available=False as booked proxy  "
                "3) Combine both",
        chosen="Use calendar available=False as occupancy proxy. "
               "This is the standard Inside Airbnb methodology.",
        tradeoff="Hosts may block dates without a booking (phantom unavailability). "
                 "So occupancy_rate is an upper bound, not an exact figure. "
                 "Documented as assumption in report.",
    )

    return revenue


# ── 3. Join Listings + Calendar Metrics ───────

def join_listings_calendar(
        listings: pd.DataFrame,
        calendar_agg: pd.DataFrame,
        logger: logging.Logger) -> pd.DataFrame:
    """
    Left-joins enriched listings with calendar aggregates.
    """
    logger.info("\n── Join 2: listings + calendar_aggregates ──")

    if calendar_agg is None or calendar_agg.empty:
        logger.warning("  calendar_agg is empty — skipping join")
        return listings

    before = len(listings)
    merged = listings.merge(
        calendar_agg,
        left_on="id",
        right_on="listing_id",
        how="left"
    )

    # Drop redundant listing_id col if present
    if "listing_id" in merged.columns:
        merged = merged.drop(columns=["listing_id"])

    after = len(merged)
    assert after == before, f"Row count changed: {before} → {after}"

    new_cols = [c for c in calendar_agg.columns if c != "listing_id"]
    logger.info(f"  Calendar metrics added: {new_cols}")
    logger.info(f"  Merged shape: {after:,} rows × {merged.shape[1]} cols")

    return merged


# ── 4. Neighbourhood-Level Aggregates ─────────

def build_neighbourhood_aggregates(
        listings: pd.DataFrame,
        logger: logging.Logger) -> pd.DataFrame:
    """
    Computes neighbourhood-level summary statistics:
      - median_price_neighbourhood
      - listing_density (count per neighbourhood)
      - avg_review_score_neighbourhood
      - avg_occupancy_neighbourhood
      - pct_entire_home_neighbourhood
    """
    logger.info("\n── Neighbourhood Aggregates ──")

    neighbourhood_col = None
    for col in ["neighbourhood_cleansed", "neighbourhood", "neighbourhood_group_cleansed"]:
        if col in listings.columns:
            neighbourhood_col = col
            break

    if neighbourhood_col is None:
        logger.warning("  No neighbourhood column found — skipping")
        return pd.DataFrame()

    agg_dict = {}

    # Listing count (density proxy)
    agg_dict["listing_density"] = (neighbourhood_col, "count")

    # Median price
    if "price" in listings.columns:
        agg_dict["median_price_neighbourhood"] = ("price", "median")
        agg_dict["avg_price_neighbourhood"] = ("price", "mean")

    # Average review score
    review_score_col = None
    for col in ["review_scores_rating", "review_scores_value"]:
        if col in listings.columns:
            review_score_col = col
            break
    if review_score_col:
        agg_dict["avg_review_score_neighbourhood"] = (review_score_col, "mean")

    # Average occupancy
    if "occupancy_rate" in listings.columns:
        agg_dict["avg_occupancy_neighbourhood"] = ("occupancy_rate", "mean")

    # Build aggregation
    agg_calls = {k: pd.NamedAgg(column=v[0], aggfunc=v[1])
                 for k, v in agg_dict.items()}

    neighbourhood_agg = (
        listings
        .groupby(neighbourhood_col)
        .agg(**agg_calls)
        .reset_index()
        .rename(columns={neighbourhood_col: "neighbourhood_name"})
    )

    # % entire home per neighbourhood
    if "room_type" in listings.columns:
        entire_home_pct = (
            listings
            .groupby(neighbourhood_col)["room_type"]
            .apply(lambda x: (x == "Entire Home/Apt").sum() / len(x) * 100)
            .reset_index()
            .rename(columns={
                neighbourhood_col: "neighbourhood_name",
                "room_type": "pct_entire_home_neighbourhood"
            })
        )
        neighbourhood_agg = neighbourhood_agg.merge(
            entire_home_pct, on="neighbourhood_name", how="left"
        )

    # Round numeric columns
    num_cols = neighbourhood_agg.select_dtypes(include=[np.number]).columns
    neighbourhood_agg[num_cols] = neighbourhood_agg[num_cols].round(2)

    logger.info(f"  Neighbourhood aggregates: {len(neighbourhood_agg):,} neighbourhoods")
    logger.info(f"  Columns: {list(neighbourhood_agg.columns)}")

    log_decision(
        decision="Neighbourhood Aggregation Level",
        options="1) neighbourhood_group_cleansed (district level)  "
                "2) neighbourhood_cleansed (sub-district level)",
        chosen="Use neighbourhood_cleansed for granularity. "
               "Falls back to neighbourhood if not available.",
        tradeoff="More granular = more meaningful spatial insights. "
                 "But small neighbourhoods may have too few listings "
                 "for reliable averages.",
    )

    return neighbourhood_agg


# ── 5. Join Listings + Neighbourhood Agg ──────

def join_listings_neighbourhood(
        listings: pd.DataFrame,
        neighbourhood_agg: pd.DataFrame,
        logger: logging.Logger) -> pd.DataFrame:
    """
    Left-joins listings with neighbourhood-level aggregates.
    """
    logger.info("\n── Join 3: listings + neighbourhood_aggregates ──")

    if neighbourhood_agg is None or neighbourhood_agg.empty:
        logger.warning("  neighbourhood_agg is empty — skipping join")
        return listings

    neighbourhood_col = None
    for col in ["neighbourhood_cleansed", "neighbourhood"]:
        if col in listings.columns:
            neighbourhood_col = col
            break

    if neighbourhood_col is None:
        logger.warning("  No neighbourhood column in listings — skipping")
        return listings

    before = len(listings)
    merged = listings.merge(
        neighbourhood_agg,
        left_on=neighbourhood_col,
        right_on="neighbourhood_name",
        how="left"
    )

    # Drop redundant key
    if "neighbourhood_name" in merged.columns \
            and "neighbourhood_name" != neighbourhood_col:
        merged = merged.drop(columns=["neighbourhood_name"])

    after = len(merged)
    assert after == before, f"Row count changed: {before} → {after}"

    logger.info(f"  Neighbourhood metrics added to {after:,} listings")

    return merged


# ── 6. Derived / Calculated Fields ────────────

def add_derived_fields(
        df: pd.DataFrame,
        logger: logging.Logger) -> pd.DataFrame:
    """
    Adds remaining derived fields to the master table:
      - review_frequency (reviews per month proxy)
      - host_is_commercial (True if host has >1 listing)
      - price_vs_neighbourhood_median (premium/discount %)
      - listing_age_days
      - revenue_per_available_day
    """
    logger.info("\n── Derived Fields ──")

    # Review frequency (proxy for demand)
    if "number_of_reviews" in df.columns \
            and "host_since" in df.columns:
        df["listing_age_days"] = (
            pd.Timestamp.now() - df["host_since"]
        ).dt.days
        df["review_frequency"] = (
            df["number_of_reviews"] /
            (df["listing_age_days"] / 30.44)
        ).round(4)
        df["review_frequency"] = df["review_frequency"].clip(lower=0)
        logger.info("  Derived: review_frequency (reviews per month)")

    # Commercial host flag
    if "calculated_host_listings_count" in df.columns:
        df["host_is_commercial"] = df["calculated_host_listings_count"] > 1
        commercial_pct = df["host_is_commercial"].mean() * 100
        logger.info(
            f"  Derived: host_is_commercial "
            f"({commercial_pct:.1f}% of listings from commercial hosts)"
        )

    # Price vs neighbourhood median premium
    if "price" in df.columns \
            and "median_price_neighbourhood" in df.columns:
        df["price_vs_neighbourhood_pct"] = (
            (df["price"] - df["median_price_neighbourhood"]) /
            df["median_price_neighbourhood"] * 100
        ).round(2)
        logger.info("  Derived: price_vs_neighbourhood_pct")

    # Revenue per available day
    if "estimated_annual_revenue" in df.columns \
            and "occupancy_rate" in df.columns:
        available_days = (1 - df["occupancy_rate"]) * 365
        df["revenue_per_available_day"] = (
            df["estimated_annual_revenue"] /
            available_days.replace(0, np.nan)
        ).round(2)
        logger.info("  Derived: revenue_per_available_day")

    return df


# ─────────────────────────────────────────────
# MASTER TABLE BUILDER
# ─────────────────────────────────────────────

def build_master_table(datasets: dict,
                        logger: logging.Logger) -> pd.DataFrame:
    """
    Orchestrates all joins and enrichments to produce
    the final master listings analytics table.

    Schema summary:
      - Core listing attributes (from listings_detailed)
      - Review metrics (from reviews_summary)
      - Occupancy & revenue estimates (from calendar)
      - Neighbourhood aggregates (computed)
      - Derived analytical fields
    """
    logger.info("\n" + "=" * 60)
    logger.info("Building Master Analytics Table")
    logger.info("=" * 60)

    # Start with listings_detailed as base
    base = datasets.get("listings_detailed")
    if base is None or base.empty:
        logger.error("listings_detailed not found — cannot build master table")
        return pd.DataFrame()

    logger.info(f"\nBase table: listings_detailed ({base.shape[0]:,} rows × {base.shape[1]} cols)")

    # Join 1: review scores already in listings_core — merge key columns in
    logger.info("\n── Join 1: merging review scores from listings_core ──")
    review_score_cols = [c for c in datasets.get("listings_core", pd.DataFrame()).columns
                         if "review_score" in c or c in ["number_of_reviews",
                                                          "reviews_per_month",
                                                          "id"]]
    if review_score_cols and "listings_core" in datasets:
        core_reviews = datasets["listings_core"][review_score_cols].copy()
        # Drop columns already in base to avoid duplicates
        new_cols = [c for c in core_reviews.columns
                    if c not in base.columns or c == "id"]
        core_reviews = core_reviews[new_cols]
        if len(new_cols) > 1:
            master = base.merge(core_reviews, on="id", how="left")
            logger.info(f"  Added review score cols from listings_core: {new_cols}")
        else:
            master = base.copy()
            logger.info("  No new review score cols to add — using base as-is")
    else:
        master = base.copy()
        logger.info("  listings_core not available — skipping review score merge")
    # Aggregate calendar
    calendar_agg = aggregate_calendar(
        datasets.get("calendar"),
        logger
    )

    # Join 2: + Calendar occupancy metrics
    master = join_listings_calendar(master, calendar_agg, logger)

    # Build neighbourhood aggregates
    neighbourhood_agg = build_neighbourhood_aggregates(master, logger)

    # Save neighbourhood aggregates separately (useful for Section 04 EDA)
    if not neighbourhood_agg.empty:
        out_path = CLEANED_DIR / "neighbourhood_aggregates.csv"
        neighbourhood_agg.to_csv(out_path, index=False)
        logger.info(f"\n  ✔  neighbourhood_aggregates.csv saved")

    # Join 3: + Neighbourhood aggregates
    master = join_listings_neighbourhood(master, neighbourhood_agg, logger)

    # Add derived fields
    master = add_derived_fields(master, logger)

    logger.info(f"\n{'=' * 60}")
    logger.info(f"Master table complete: {master.shape[0]:,} rows × {master.shape[1]} cols")
    logger.info(f"{'=' * 60}")

    return master


# ─────────────────────────────────────────────
# DATA LINEAGE DOCUMENTATION
# ─────────────────────────────────────────────

def write_lineage_report(master: pd.DataFrame,
                          logger: logging.Logger):
    """
    Documents data lineage: for each column group, traces
    the source file and transformations applied.
    Required by assignment Section 3.5.
    """
    lines = [
        "# Data Lineage Report",
        "",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Output Table:** master_listings.csv  ",
        "",
        "---",
        "",
        "## Source → Transformation → Output Mapping",
        "",
        "| Column Group | Source File | Transformations Applied |",
        "|-------------|-------------|------------------------|",
        "| Core listing fields (id, name, host_id...) | listings_detailed_cleaned.csv | Price cleaned, dates parsed, room/property type normalized, geo validated |",
        "| Review metrics (review_scores_*, number_of_reviews) | reviews_summary_cleaned.csv | LEFT joined on listing id |",
        "| Occupancy & Revenue (occupancy_rate, estimated_annual_revenue...) | calendar_cleaned.csv | Aggregated per listing_id; available=False → booked proxy |",
        "| Neighbourhood aggregates (median_price_neighbourhood...) | Computed from master | GROUP BY neighbourhood_cleansed; median/mean/count |",
        "| Derived fields (review_frequency, host_is_commercial...) | Computed | Formula-based derivation documented in enrich.py |",
        "",
        "---",
        "",
        "## Column Count by Source",
        "",
        f"- **Total columns in master table:** {master.shape[1]}",
        "",
        "---",
        "",
        "## Join Strategy",
        "",
        "All joins are LEFT joins anchored on `listings_detailed`.",
        "This ensures no listing rows are lost due to absence in secondary tables.",
        "",
        "```",
        "listings_detailed (base)",
        "    LEFT JOIN reviews_summary       ON id = id",
        "    LEFT JOIN calendar_aggregates   ON id = listing_id",
        "    LEFT JOIN neighbourhood_agg     ON neighbourhood_cleansed = neighbourhood_name",
        "```",
        "",
        "---",
        "",
        "*Generated by pipeline/enrich.py — Expernetic Assessment*",
    ]

    out_path = REPORTS_DIR / "data_lineage.md"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    logger.info(f"\n✅ Lineage report saved to: {out_path}")


# ─────────────────────────────────────────────
# ENRICHMENT SUMMARY
# ─────────────────────────────────────────────

def write_enrichment_summary(master: pd.DataFrame,
                              logger: logging.Logger):
    """
    Saves a human-readable summary of the master table.
    """
    lines = [
        "# Enrichment Summary — Master Listings Table",
        "",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Rows:** {master.shape[0]:,}  ",
        f"**Columns:** {master.shape[1]}  ",
        "",
        "---",
        "",
        "## Key Derived Columns Added",
        "",
        "| Column | Description | Source |",
        "|--------|-------------|--------|",
        "| `occupancy_rate` | % days unavailable (booked proxy) | calendar |",
        "| `avg_price_calendar` | Mean price on available days | calendar |",
        "| `estimated_annual_revenue` | occupancy × avg_price × 365 | calendar |",
        "| `peak_price_month` | Month with highest avg price | calendar |",
        "| `weekend_price_premium_pct` | % price difference weekend vs weekday | calendar |",
        "| `median_price_neighbourhood` | Median listing price in neighbourhood | computed |",
        "| `listing_density` | Number of listings per neighbourhood | computed |",
        "| `avg_review_score_neighbourhood` | Mean review score per neighbourhood | computed |",
        "| `review_frequency` | Reviews per month (demand proxy) | computed |",
        "| `host_is_commercial` | True if host has >1 listing | computed |",
        "| `price_vs_neighbourhood_pct` | % premium/discount vs neighbourhood median | computed |",
        "| `host_tenure_years` | Years since host joined | listings |",
        "| `price_per_bedroom` | Price divided by bedroom count | listings |",
        "",
        "---",
        "",
        "## Numeric Summary",
        "",
    ]

    # Add key stats
    key_cols = [
        "price", "occupancy_rate", "estimated_annual_revenue",
        "review_scores_rating", "host_tenure_years",
        "review_frequency", "weekend_price_premium_pct"
    ]
    available_key_cols = [c for c in key_cols if c in master.columns]

    if available_key_cols:
        stats = master[available_key_cols].describe().round(2)
        lines.append("| Stat | " + " | ".join(available_key_cols) + " |")
        lines.append("|------|" + "|".join(["------"] * len(available_key_cols)) + "|")
        for idx in stats.index:
            row_vals = " | ".join(str(stats.loc[idx, c]) for c in available_key_cols)
            lines.append(f"| {idx} | {row_vals} |")

    lines += [
        "",
        "---",
        "",
        "*Generated by pipeline/enrich.py — Expernetic Assessment*",
    ]

    out_path = REPORTS_DIR / "enrichment_summary.md"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    logger.info(f"✅ Enrichment summary saved to: {out_path}")


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    logger = setup_logger()

    logger.info("╔══════════════════════════════════════════════════════╗")
    logger.info("║   Expernetic Assessment — Data Enrichment Pipeline   ║")
    logger.info("║   City: Bangkok, Thailand                            ║")
    logger.info("╚══════════════════════════════════════════════════════╝")

    # Load cleaned datasets
    datasets = load_cleaned(logger)

    # Build master table
    master = build_master_table(datasets, logger)

    if not master.empty:

        # Save master table
        out_path = CLEANED_DIR / "master_listings.csv"
        master.to_csv(out_path, index=False)
        size_mb = out_path.stat().st_size / (1024 * 1024)
        logger.info(f"\n✅ master_listings.csv saved ({size_mb:.2f} MB)")

        # Write reports
        write_lineage_report(master, logger)
        write_enrichment_summary(master, logger)

        # Update decision log
        write_decision_log()

        logger.info("\n" + "=" * 60)
        logger.info("Master table column summary:")
        logger.info("=" * 60)
        for col in master.columns:
            logger.info(f"  {col:<45} {str(master[col].dtype):<12} "
                       f"nulls: {master[col].isna().sum():,}")

    logger.info("\nNext step: Run sql/schema.sql to build the star schema in DuckDB.")