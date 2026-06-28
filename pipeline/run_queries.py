"""
run_queries.py
--------------
Executes all analytical queries from sql/analytical_queries.sql
against the DuckDB star schema and saves results to reports/.

Author: Imasha
Assignment: Expernetic Data Engineer Intern
City: Bangkok, Thailand
"""

import duckdb
import pandas as pd
from pathlib import Path
from datetime import datetime
import sys
sys.path.append(str(Path(__file__).parent))
from ingest import setup_logger

DB_PATH      = Path("database/airbnb.duckdb")
QUERY_FILE   = Path("sql/analytical_queries.sql")
REPORTS_DIR  = Path("reports/query_results")
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def parse_queries(sql_text: str) -> list:
    """
    Splits the SQL file into individual named queries.
    Uses the comment header (-- A1., -- B2. etc) as the name.
    """
    queries = []
    current_name = "Query"
    current_sql  = []

    for line in sql_text.splitlines():
        stripped = line.strip()

        # Detect named query block
        if stripped.startswith("-- ") and len(stripped) > 5 \
                and stripped[3:5].replace(".", "").isalnum() \
                and "." in stripped[3:6]:
            # Save previous query
            sql = "\n".join(current_sql).strip()
            if sql and not sql.startswith("--") \
                    and "SELECT" in sql.upper():
                queries.append((current_name, sql))
            # Start new query
            current_name = stripped[3:].strip()
            current_sql  = []
        elif stripped.startswith("-- ==") or stripped == "":
            # Section divider or blank — flush if we have a query
            sql = "\n".join(current_sql).strip()
            if sql and "SELECT" in sql.upper():
                queries.append((current_name, sql))
                current_sql = []
        else:
            current_sql.append(line)

    # Flush last query
    sql = "\n".join(current_sql).strip()
    if sql and "SELECT" in sql.upper():
        queries.append((current_name, sql))

    return queries


def run_all_queries(logger):
    """
    Connects to DuckDB, runs all queries, prints and saves results.
    """
    con = duckdb.connect(str(DB_PATH), read_only=True)
    sql_text = QUERY_FILE.read_text(encoding="utf-8")

    # Run each section query by query
    sections = {
        "A": "Pricing Analysis",
        "B": "Occupancy & Revenue",
        "C": "Host & Supply",
        "D": "Review & Demand",
        "E": "Geographic Analysis",
        "F": "Temporal Analysis",
        "G": "Business Intelligence",
    }

    # Split on section dividers
    all_queries = []
    current_section = ""
    for line in sql_text.splitlines():
        for code, name in sections.items():
            if f"-- {code}." in line:
                # Extract query name
                current_section = line.replace("--", "").strip()
                break

    # Simple approach: split by SELECT statements
    raw_queries = [q.strip() for q in sql_text.split(";") if "SELECT" in q.upper()]

    # Extract names from comment above each SELECT
    named_queries = []
    lines = sql_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        # Look for query ID comment like "-- A1." or "-- B2."
        if (line.startswith("-- ") and len(line) > 5
                and line[3].isalpha() and line[4].isdigit()
                and line[5] == "."):
            name = line[3:].strip()
            # Collect SQL until next named block or end
            sql_lines = []
            i += 1
            while i < len(lines):
                next_line = lines[i].strip()
                # Stop at next named query, section divider, or end
                if (next_line.startswith("-- ") and len(next_line) > 5
                        and next_line[3].isalpha()
                        and len(next_line) > 4
                        and next_line[4].isdigit()):
                    break
                if next_line.startswith("-- ==="):
                    break
                sql_lines.append(lines[i])
                i += 1
            sql = "\n".join(sql_lines).strip().rstrip(";")
            if sql and "SELECT" in sql.upper():
                named_queries.append((name, sql))
        else:
            i += 1

    logger.info(f"Found {len(named_queries)} named queries to execute")
    logger.info("=" * 60)

    summary_lines = [
        "# Analytical Query Results",
        "",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"**Database:** {DB_PATH}",
        "",
        "---",
        "",
    ]

    for name, sql in named_queries:
        logger.info(f"\nRunning: {name}")
        try:
            df = con.execute(sql).df()
            logger.info(f"  → {len(df)} rows returned")
            print(f"\n{'='*60}")
            print(f"  {name}")
            print(f"{'='*60}")
            print(df.to_string(index=False))

            # Save each result as CSV
            safe_name = name[:50].replace("/", "_").replace(" ", "_").replace(".", "")
            csv_path = REPORTS_DIR / f"{safe_name}.csv"
            df.to_csv(csv_path, index=False)

            # Add to summary report
            summary_lines += [
                f"## {name}",
                "",
                df.to_markdown(index=False) if hasattr(df, "to_markdown")
                else df.to_string(index=False),
                "",
                "---",
                "",
            ]

        except Exception as e:
            logger.error(f"  Query failed: {e}")
            summary_lines += [
                f"## {name}",
                f"**Error:** {e}",
                "",
                "---",
                "",
            ]

    # Save summary markdown
    summary_path = Path("reports") / "analytical_results.md"
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write("\n".join(summary_lines))

    logger.info(f"\n✅ Results saved to reports/query_results/")
    logger.info(f"✅ Summary saved to reports/analytical_results.md")
    con.close()


if __name__ == "__main__":
    logger = setup_logger()

    logger.info("╔══════════════════════════════════════════════════════╗")
    logger.info("║   Expernetic Assessment — Analytical Queries Runner  ║")
    logger.info("║   City: Bangkok, Thailand                            ║")
    logger.info("╚══════════════════════════════════════════════════════╝")

    run_all_queries(logger)
    logger.info("\nNext step: notebooks/04_eda.ipynb for Section 04 EDA visualizations.")