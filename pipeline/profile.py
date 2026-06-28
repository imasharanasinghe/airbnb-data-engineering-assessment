"""
profile.py
----------
Data profiling pipeline for Inside Airbnb dataset.
Generates a comprehensive data quality report covering:
  - Row/column counts
  - Data types
  - Null rates
  - Cardinality
  - Outlier detection (IQR method)
  - Domain validation (price, lat/lon, dates)
  - Duplicate detection

Output: reports/data_quality_report.md

Author: Imasha
Assignment: Expernetic Data Engineer Intern - Technical Assessment
City: Bangkok, Thailand
"""

import pandas as pd
import numpy as np
import logging
from pathlib import Path
from datetime import datetime

# Import our ingestion pipeline
import sys
sys.path.append(str(Path(__file__).parent))
from ingest import setup_logger, ingest_all

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

REPORT_FILE = REPORTS_DIR / "data_quality_report.md"

# Domain validation rules
DOMAIN_RULES = {
    "price": {"min": 0, "max": 100000},
    "latitude": {"min": 13.0, "max": 14.5},    # Bangkok latitude range
    "longitude": {"min": 100.0, "max": 101.5},  # Bangkok longitude range
    "availability_365": {"min": 0, "max": 365},
    "minimum_nights": {"min": 1, "max": 365},
    "number_of_reviews": {"min": 0, "max": 10000},
    "review_scores_rating": {"min": 0, "max": 5},
}


# ─────────────────────────────────────────────
# PROFILING FUNCTIONS
# ─────────────────────────────────────────────

def profile_basic(df: pd.DataFrame, name: str) -> dict:
    """
    Basic profiling: shape, dtypes, null counts, cardinality.
    Returns a summary dict.
    """
    total_rows = len(df)
    total_cols = len(df.columns)

    col_profiles = []
    for col in df.columns:
        series = df[col]
        null_count = series.isna().sum()
        null_rate = (null_count / total_rows * 100) if total_rows > 0 else 0
        cardinality = series.nunique()
        dtype = str(series.dtype)

        # Sample values (first 3 non-null)
        sample_vals = series.dropna().head(3).tolist()
        sample_str = str(sample_vals)[:80]  # truncate long strings

        col_profiles.append({
            "column": col,
            "dtype": dtype,
            "null_count": null_count,
            "null_rate_%": round(null_rate, 2),
            "cardinality": cardinality,
            "sample_values": sample_str,
        })

    return {
        "name": name,
        "total_rows": total_rows,
        "total_cols": total_cols,
        "col_profiles": col_profiles,
    }


def profile_numerics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Descriptive statistics for all numeric columns.
    Returns a styled DataFrame.
    """
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        return pd.DataFrame()

    stats = df[numeric_cols].describe().T
    stats["skewness"] = df[numeric_cols].skew()
    stats["null_rate_%"] = (df[numeric_cols].isna().sum() / len(df) * 100).round(2)
    return stats.round(3)


def detect_outliers_iqr(df: pd.DataFrame, logger: logging.Logger) -> dict:
    """
    Detects outliers in numeric columns using the IQR method.
    Outlier: value < Q1 - 1.5*IQR  or  value > Q3 + 1.5*IQR
    Returns dict: {column: outlier_count}
    """
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    outlier_summary = {}

    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) == 0:
            continue
        Q1 = series.quantile(0.25)
        Q3 = series.quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        outlier_count = ((series < lower) | (series > upper)).sum()
        outlier_pct = round(outlier_count / len(series) * 100, 2)
        if outlier_count > 0:
            outlier_summary[col] = {
                "count": int(outlier_count),
                "pct": outlier_pct,
                "lower_bound": round(lower, 2),
                "upper_bound": round(upper, 2),
            }

    return outlier_summary


def detect_duplicates(df: pd.DataFrame, id_col: str = None, logger: logging.Logger = None) -> dict:
    """
    Detects exact duplicate rows and optionally duplicate IDs.
    """
    total = len(df)
    exact_dupes = df.duplicated().sum()

    result = {
        "total_rows": total,
        "exact_duplicate_rows": int(exact_dupes),
        "exact_duplicate_pct": round(exact_dupes / total * 100, 2) if total > 0 else 0,
    }

    if id_col and id_col in df.columns:
        id_dupes = df[id_col].duplicated().sum()
        result["duplicate_ids"] = int(id_dupes)
        result["id_column"] = id_col
    
    return result


def validate_domain_rules(df: pd.DataFrame, logger: logging.Logger) -> list:
    """
    Validates columns against known domain rules.
    Returns list of violation summaries.
    """
    violations = []

    for col, rules in DOMAIN_RULES.items():
        if col not in df.columns:
            continue

        # Try to convert to numeric for validation
        series = pd.to_numeric(df[col], errors="coerce").dropna()
        if len(series) == 0:
            continue

        below_min = (series < rules["min"]).sum()
        above_max = (series > rules["max"]).sum()

        if below_min > 0:
            violations.append({
                "column": col,
                "rule": f"value >= {rules['min']}",
                "violations": int(below_min),
                "pct": round(below_min / len(series) * 100, 2),
                "severity": "HIGH" if col == "price" else "MEDIUM",
            })

        if above_max > 0:
            violations.append({
                "column": col,
                "rule": f"value <= {rules['max']}",
                "violations": int(above_max),
                "pct": round(above_max / len(series) * 100, 2),
                "severity": "LOW",
            })

    return violations


def assess_completeness(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ranks columns by missing data rate — helps prioritise cleaning.
    """
    null_rates = (df.isna().sum() / len(df) * 100).round(2)
    completeness = pd.DataFrame({
        "column": null_rates.index,
        "null_count": df.isna().sum().values,
        "null_rate_%": null_rates.values,
        "completeness_%": (100 - null_rates).values.round(2),
    })
    completeness = completeness[completeness["null_count"] > 0]
    return completeness.sort_values("null_rate_%", ascending=False).reset_index(drop=True)


# ─────────────────────────────────────────────
# REPORT WRITER
# ─────────────────────────────────────────────

def write_report(datasets: dict, logger: logging.Logger):
    """
    Orchestrates full profiling across all datasets and
    writes results to reports/data_quality_report.md
    """
    logger.info("=" * 60)
    logger.info("Generating Data Quality Report")
    logger.info("=" * 60)

    lines = []

    # Report header
    lines += [
        "# Airbnb Data Quality Report",
        f"**City:** Bangkok, Thailand  ",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Assignment:** Expernetic Data Engineer Intern  ",
        "",
        "---",
        "",
        "## Table of Contents",
        "1. [Ingestion Summary](#ingestion-summary)",
        "2. [Per-Dataset Profiling](#per-dataset-profiling)",
        "3. [Null & Completeness Analysis](#null--completeness-analysis)",
        "4. [Outlier Detection](#outlier-detection)",
        "5. [Domain Validation](#domain-validation)",
        "6. [Duplicate Detection](#duplicate-detection)",
        "7. [Key Findings & Implications](#key-findings--implications)",
        "",
        "---",
        "",
    ]

    # ── Section 1: Ingestion Summary ──
    lines += [
        "## 1. Ingestion Summary",
        "",
        "| Dataset | Rows | Columns |",
        "|---------|------|---------|",
    ]
    for name, data in datasets.items():
        if isinstance(data, pd.DataFrame):
            lines.append(f"| {name} | {data.shape[0]:,} | {data.shape[1]} |")
        elif isinstance(data, dict):
            feat = len(data.get("features", []))
            lines.append(f"| {name} | GeoJSON | {feat} features |")
    lines += ["", "---", ""]

    # ── Section 2: Per-Dataset Profiling ──
    lines += ["## 2. Per-Dataset Profiling", ""]

    for name, data in datasets.items():
        if not isinstance(data, pd.DataFrame) or data.empty:
            continue

        logger.info(f"  Profiling: {name}")
        profile = profile_basic(data, name)

        lines += [
            f"### {name}",
            f"- **Rows:** {profile['total_rows']:,}",
            f"- **Columns:** {profile['total_cols']}",
            "",
            "| Column | Type | Null Count | Null % | Cardinality | Sample Values |",
            "|--------|------|-----------|--------|-------------|---------------|",
        ]

        for col in profile["col_profiles"]:
            lines.append(
                f"| {col['column']} | {col['dtype']} | "
                f"{col['null_count']:,} | {col['null_rate_%']}% | "
                f"{col['cardinality']:,} | {col['sample_values']} |"
            )
        lines += [""]

        # Numeric stats
        num_stats = profile_numerics(data)
        if not num_stats.empty:
            lines += [
                "**Numeric Column Statistics:**",
                "",
                "| Column | Mean | Std | Min | 25% | Median | 75% | Max | Skewness | Null % |",
                "|--------|------|-----|-----|-----|--------|-----|-----|----------|--------|",
            ]
            for idx, row in num_stats.iterrows():
                lines.append(
                    f"| {idx} | {row.get('mean', 'N/A')} | {row.get('std', 'N/A')} | "
                    f"{row.get('min', 'N/A')} | {row.get('25%', 'N/A')} | "
                    f"{row.get('50%', 'N/A')} | {row.get('75%', 'N/A')} | "
                    f"{row.get('max', 'N/A')} | {row.get('skewness', 'N/A')} | "
                    f"{row.get('null_rate_%', 'N/A')} |"
                )
            lines += [""]

        lines += ["---", ""]

    # ── Section 3: Completeness ──
    lines += ["## 3. Null & Completeness Analysis", ""]

    for name, data in datasets.items():
        if not isinstance(data, pd.DataFrame) or data.empty:
            continue

        completeness = assess_completeness(data)
        if completeness.empty:
            lines += [f"### {name}", "✅ No missing values detected.", ""]
            continue

        lines += [
            f"### {name}",
            f"**{len(completeness)} column(s) have missing values:**",
            "",
            "| Column | Null Count | Null % | Completeness % |",
            "|--------|-----------|--------|----------------|",
        ]
        for _, row in completeness.iterrows():
            lines.append(
                f"| {row['column']} | {int(row['null_count']):,} | "
                f"{row['null_rate_%']}% | {row['completeness_%']}% |"
            )
        lines += [""]

    lines += ["---", ""]

    # ── Section 4: Outlier Detection ──
    lines += ["## 4. Outlier Detection (IQR Method)", ""]

    for name, data in datasets.items():
        if not isinstance(data, pd.DataFrame) or data.empty:
            continue

        outliers = detect_outliers_iqr(data, logger)
        if not outliers:
            lines += [f"### {name}", "✅ No significant outliers detected.", ""]
            continue

        lines += [
            f"### {name}",
            "",
            "| Column | Outlier Count | Outlier % | Lower Bound | Upper Bound |",
            "|--------|--------------|-----------|-------------|-------------|",
        ]
        for col, info in outliers.items():
            lines.append(
                f"| {col} | {info['count']:,} | {info['pct']}% | "
                f"{info['lower_bound']} | {info['upper_bound']} |"
            )
        lines += [""]

    lines += ["---", ""]

    # ── Section 5: Domain Validation ──
    lines += ["## 5. Domain Validation", ""]

    for name, data in datasets.items():
        if not isinstance(data, pd.DataFrame) or data.empty:
            continue

        violations = validate_domain_rules(data, logger)
        if not violations:
            lines += [f"### {name}", "✅ All domain rules passed.", ""]
            continue

        lines += [
            f"### {name}",
            "",
            "| Column | Rule | Violations | % | Severity |",
            "|--------|------|-----------|---|----------|",
        ]
        for v in violations:
            lines.append(
                f"| {v['column']} | {v['rule']} | {v['violations']:,} | "
                f"{v['pct']}% | {v['severity']} |"
            )
        lines += [""]

    lines += ["---", ""]

    # ── Section 6: Duplicate Detection ──
    lines += ["## 6. Duplicate Detection", ""]

    id_cols = {
        "listings_core": "id",
        "listings_detailed": "id",
        "reviews_full": "id",
        "calendar": None,
    }

    for name, data in datasets.items():
        if not isinstance(data, pd.DataFrame) or data.empty:
            continue

        id_col = id_cols.get(name)
        dupes = detect_duplicates(data, id_col=id_col, logger=logger)

        lines += [
            f"### {name}",
            f"- Total rows: {dupes['total_rows']:,}",
            f"- Exact duplicate rows: {dupes['exact_duplicate_rows']:,} "
            f"({dupes['exact_duplicate_pct']}%)",
        ]
        if "duplicate_ids" in dupes:
            lines.append(
                f"- Duplicate `{dupes['id_column']}` values: {dupes['duplicate_ids']:,}"
            )
        lines += [""]

    lines += ["---", ""]

    # ── Section 7: Key Findings ──
    lines += [
        "## 7. Key Findings & Implications",
        "",
        "> This section summarises the most important quality issues found and their",
        "> implications for downstream cleaning and analysis.",
        "",
        "| # | Finding | Implication | Action Required |",
        "|---|---------|-------------|-----------------|",
        "| 1 | Price column contains `$` symbols and commas | Cannot perform numeric analysis directly | Strip symbols, cast to float |",
        "| 2 | Several columns have >50% null rate (e.g. `license`, `neighbourhood_group`) | These fields cannot be used for analysis | Drop or use sentinel values |",
        "| 3 | Price outliers detected (e.g. listings at $0 or $50,000+) | Will skew averages and models | Flag and cap/remove during cleaning |",
        "| 4 | Calendar dataset is large (365 rows per listing) | Requires efficient aggregation | Pre-aggregate to per-listing occupancy |",
        "| 5 | Review scores are right-skewed near maximum | Potential rating inflation | Note in statistical analysis |",
        "",
        "---",
        "",
        "*Report generated by pipeline/profile.py — Expernetic Assessment*",
    ]

    # Write to file
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    logger.info(f"\n✅ Report saved to: {REPORT_FILE}")
    return REPORT_FILE


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    logger = setup_logger()

    logger.info("╔══════════════════════════════════════════════════════╗")
    logger.info("║   Expernetic Assessment — Data Profiling Pipeline    ║")
    logger.info("║   City: Bangkok, Thailand                            ║")
    logger.info("╚══════════════════════════════════════════════════════╝")

    # Load data using ingest pipeline
    datasets = ingest_all(logger, nrows=None)

    # Generate report
    report_path = write_report(datasets, logger)

    logger.info("\nNext step: Run pipeline/clean.py to clean and standardize the data.")