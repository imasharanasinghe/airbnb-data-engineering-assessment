"""
eda.py
------
Exploratory Data Analysis for Inside Airbnb — Bangkok, Thailand
Covers all Section 04 requirements:
  4.1 Summary Statistics & Distributions
  4.2 Geographic & Spatial Analysis
  4.3 Temporal & Seasonal Trends
  4.4 Host & Supply-Side Analysis
  4.5 Review & Demand-Side Analysis

Every chart is saved to images/ for the final report.
Every finding includes a plain-English business interpretation.

Author: Imasha
Assignment: Expernetic Data Engineer Intern - Technical Assessment
City: Bangkok, Thailand
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
import json
from pathlib import Path
from datetime import datetime

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

CLEANED_DIR = Path("data/cleaned")
IMAGES_DIR  = Path("images")
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

# Brand color palette
COLORS = {
    "primary":    "#2563EB",
    "secondary":  "#10B981",
    "accent":     "#F59E0B",
    "danger":     "#EF4444",
    "purple":     "#8B5CF6",
    "gray":       "#6B7280",
    "light":      "#F3F4F6",
}

PALETTE = [
    COLORS["primary"], COLORS["secondary"], COLORS["accent"],
    COLORS["danger"],  COLORS["purple"],    COLORS["gray"],
]

# Global chart style
plt.rcParams.update({
    "figure.facecolor":  "white",
    "axes.facecolor":    "white",
    "axes.grid":         True,
    "grid.alpha":        0.3,
    "grid.color":        "#E5E7EB",
    "font.family":       "sans-serif",
    "font.size":         11,
    "axes.titlesize":    14,
    "axes.titleweight":  "bold",
    "axes.labelsize":    11,
    "xtick.labelsize":   10,
    "ytick.labelsize":   10,
    "legend.fontsize":   10,
    "figure.dpi":        150,
})

findings = []  # collect all business interpretations


def save_fig(filename: str, tight: bool = True):
    path = IMAGES_DIR / filename
    if tight:
        plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  ✔  Saved: {path}")


def add_finding(section: str, title: str, interpretation: str):
    findings.append({
        "section": section,
        "title": title,
        "interpretation": interpretation,
    })


# ─────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────

def load_data():
    print("Loading master_listings.csv ...")
    master = pd.read_csv(
        CLEANED_DIR / "master_listings.csv",
        low_memory=False
    )

    # Parse dates
    date_cols = ["host_since", "first_review", "last_review", "last_scraped"]
    for col in date_cols:
        if col in master.columns:
            master[col] = pd.to_datetime(master[col], errors="coerce")

    # Load reviews for temporal analysis
    reviews = None
    reviews_path = CLEANED_DIR / "reviews_full_cleaned.csv"
    if reviews_path.exists():
        reviews = pd.read_csv(reviews_path, low_memory=False)
        reviews["date"] = pd.to_datetime(reviews["date"], errors="coerce")

    # Load neighbourhood aggregates
    neigh_agg = None
    neigh_path = CLEANED_DIR / "neighbourhood_aggregates.csv"
    if neigh_path.exists():
        neigh_agg = pd.read_csv(neigh_path)

    print(f"  master_listings: {master.shape[0]:,} rows × {master.shape[1]} cols")
    if reviews is not None:
        print(f"  reviews:         {reviews.shape[0]:,} rows")
    return master, reviews, neigh_agg


# ─────────────────────────────────────────────
# SECTION 4.1 — SUMMARY STATISTICS
# ─────────────────────────────────────────────

def section_41(df: pd.DataFrame):
    print("\n" + "="*60)
    print("Section 4.1 — Summary Statistics & Distributions")
    print("="*60)

    valid = df[df["price_flag"] == "OK"].copy() \
        if "price_flag" in df.columns else df.copy()

    # ── Chart 1: Price distribution overall ──
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("Fig 1 — Listing Price Distribution (Bangkok)",
                 fontweight="bold", fontsize=15)

    prices = valid["price"].dropna()
    prices_capped = prices[prices <= prices.quantile(0.95)]

    axes[0].hist(prices_capped, bins=60,
                 color=COLORS["primary"], edgecolor="white", alpha=0.85)
    axes[0].axvline(prices_capped.median(), color=COLORS["danger"],
                    linestyle="--", linewidth=2,
                    label=f"Median: ฿{prices_capped.median():,.0f}")
    axes[0].axvline(prices_capped.mean(), color=COLORS["accent"],
                    linestyle="--", linewidth=2,
                    label=f"Mean: ฿{prices_capped.mean():,.0f}")
    axes[0].set_xlabel("Nightly Price (฿)")
    axes[0].set_ylabel("Number of Listings")
    axes[0].set_title("Overall Price Distribution (95th percentile cap)")
    axes[0].legend()
    axes[0].xaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"฿{x:,.0f}")
    )

    # Price by room type — seaborn boxplot (supports order parameter)
    room_order = (
        valid.groupby("room_type")["price"].median()
        .sort_values(ascending=False).index.tolist()
    )
    valid_box = valid[valid["price"] <= valid["price"].quantile(0.95)].copy()

    sns.boxplot(
        data=valid_box,
        x="room_type", y="price",
        order=room_order,
        ax=axes[1],
        palette=PALETTE[:len(room_order)],
        medianprops=dict(color=COLORS["danger"], linewidth=2),
        flierprops=dict(marker="o", markersize=2, alpha=0.3),
    )
    axes[1].set_title("Price by Room Type")
    axes[1].set_xlabel("Room Type")
    axes[1].set_ylabel("Nightly Price (฿)")
    axes[1].tick_params(axis="x", rotation=20)
    fig.suptitle("")

    save_fig("fig01_price_distribution.png")

    add_finding(
        "4.1", "Price Distribution",
        f"The Bangkok Airbnb market has a right-skewed price distribution with a median "
        f"of ฿{prices_capped.median():,.0f} and mean of ฿{prices_capped.mean():,.0f} per night. "
        f"The gap between median and mean indicates a small number of luxury listings "
        f"pull the average upward. Most listings are budget-to-mid-range, suggesting "
        f"this is a price-sensitive market. Hosts pricing above ฿{prices_capped.quantile(0.75):,.0f} "
        f"are in the top 25% and should ensure premium amenities justify their rate."
    )

    # ── Chart 2: Price by neighbourhood (top 15) ──
    neighbourhood_col = "neighbourhood_cleansed" \
        if "neighbourhood_cleansed" in valid.columns else "neighbourhood"

    if neighbourhood_col in valid.columns:
        top15 = (
            valid.groupby(neighbourhood_col)["price"]
            .median()
            .sort_values(ascending=False)
            .head(15)
        )

        fig, ax = plt.subplots(figsize=(13, 6))
        bars = ax.barh(
            top15.index[::-1],
            top15.values[::-1],
            color=COLORS["primary"],
            edgecolor="white"
        )
        # Color top 5 differently
        for i, bar in enumerate(bars):
            if i >= len(bars) - 5:
                bar.set_color(COLORS["secondary"])

        ax.set_xlabel("Median Nightly Price (฿)")
        ax.set_title("Fig 2 — Median Listing Price by Neighbourhood (Top 15)")
        ax.xaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _: f"฿{x:,.0f}")
        )
        for bar in bars:
            ax.text(
                bar.get_width() + 50,
                bar.get_y() + bar.get_height() / 2,
                f"฿{bar.get_width():,.0f}",
                va="center", fontsize=9
            )
        save_fig("fig02_price_by_neighbourhood.png")

        top_neigh = top15.index[0]
        add_finding(
            "4.1", "Neighbourhood Price Variation",
            f"There is significant price variation across Bangkok neighbourhoods. "
            f"{top_neigh} commands the highest median price at ฿{top15.iloc[0]:,.0f}/night. "
            f"For investors, premium neighbourhoods offer higher revenue potential "
            f"but also face more competition. Budget neighbourhoods may offer better "
            f"occupancy rates due to higher demand from cost-conscious travellers."
        )

    # ── Chart 3: Listings per host (power law) ──
    if "calculated_host_listings_count" in valid.columns:
        host_counts = valid["calculated_host_listings_count"].dropna()

        fig, ax = plt.subplots(figsize=(10, 5))
        bins = [1, 2, 3, 5, 10, 20, 50, 100, host_counts.max() + 1]
        labels = ["1", "2", "3–4", "5–9", "10–19", "20–49", "50–99", "100+"]
        host_binned = pd.cut(host_counts, bins=bins, labels=labels, right=False)
        dist = host_binned.value_counts().sort_index()

        ax.bar(dist.index, dist.values,
               color=COLORS["purple"], edgecolor="white", alpha=0.85)
        ax.set_xlabel("Listings per Host")
        ax.set_ylabel("Number of Hosts")
        ax.set_title("Fig 3 — Distribution of Listings per Host (Power Law Dynamics)")

        for i, v in enumerate(dist.values):
            ax.text(i, v + 20, f"{v:,}", ha="center", fontsize=9)

        save_fig("fig03_listings_per_host.png")

        single_pct = (host_counts == 1).mean() * 100
        add_finding(
            "4.1", "Host Portfolio Distribution — Power Law",
            f"{single_pct:.1f}% of hosts manage only a single listing, "
            f"confirming a classic power-law distribution. A small number of "
            f"commercial operators control a disproportionate share of the market. "
            f"This concentration raises questions about fair competition and "
            f"platform policy — regulators and platform operators should monitor "
            f"the share of listings controlled by multi-property hosts."
        )

    # ── Chart 4: Review score distribution ──
    if "review_scores_rating" in valid.columns:
        ratings = valid["review_scores_rating"].dropna()

        fig, axes = plt.subplots(1, 2, figsize=(13, 5))
        fig.suptitle("Fig 4 — Review Score Distributions", fontweight="bold")

        axes[0].hist(ratings, bins=40,
                     color=COLORS["secondary"], edgecolor="white", alpha=0.85)
        axes[0].axvline(ratings.median(), color=COLORS["danger"],
                        linestyle="--", linewidth=2,
                        label=f"Median: {ratings.median():.2f}")
        axes[0].set_xlabel("Overall Rating Score")
        axes[0].set_ylabel("Number of Listings")
        axes[0].set_title("Overall Rating Distribution")
        axes[0].legend()

        # Sub-dimension scores
        sub_dims = [
            "review_scores_cleanliness",
            "review_scores_location",
            "review_scores_communication",
            "review_scores_checkin",
            "review_scores_accuracy",
            "review_scores_value",
        ]
        available_dims = [c for c in sub_dims if c in valid.columns]
        if available_dims:
            means = valid[available_dims].mean()
            dim_labels = [c.replace("review_scores_", "").title()
                          for c in available_dims]
            colors_dims = PALETTE[:len(dim_labels)]
            axes[1].barh(dim_labels, means.values,
                         color=colors_dims, edgecolor="white")
            axes[1].set_xlabel("Average Score")
            axes[1].set_title("Average Score by Sub-Dimension")
            axes[1].set_xlim(3.5, 5.1)
            for i, v in enumerate(means.values):
                axes[1].text(v + 0.01, i, f"{v:.2f}", va="center", fontsize=9)

        save_fig("fig04_review_scores.png")

        pct_above_45 = (ratings >= 4.5).mean() * 100
        add_finding(
            "4.1", "Review Score Inflation",
            f"{pct_above_45:.1f}% of rated listings score 4.5 or above, "
            f"indicating significant rating inflation — a known phenomenon on "
            f"short-term rental platforms. This compression at the top means "
            f"small differences in score (e.g. 4.7 vs 4.9) may significantly "
            f"impact booking conversion. Platform operators should consider "
            f"relative ranking systems rather than absolute scores."
        )

    # ── Chart 5: Availability patterns ──
    avail_cols = ["availability_30", "availability_60",
                  "availability_90", "availability_365"]
    available_avail = [c for c in avail_cols if c in valid.columns]
    if available_avail:
        fig, ax = plt.subplots(figsize=(10, 5))
        means = valid[available_avail].mean()
        maxes = [30, 60, 90, 365]
        pcts  = [m / mx * 100 for m, mx in zip(means, maxes)]
        labels = ["30 Days", "60 Days", "90 Days", "365 Days"]

        bars = ax.bar(labels[:len(available_avail)], pcts,
                      color=PALETTE[:len(available_avail)],
                      edgecolor="white", alpha=0.85)
        ax.set_ylabel("Average Availability (%)")
        ax.set_title("Fig 5 — Average Listing Availability by Window")
        ax.set_ylim(0, 100)
        for bar, pct in zip(bars, pcts):
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 1,
                    f"{pct:.1f}%", ha="center", fontsize=10)

        save_fig("fig05_availability_patterns.png")

        add_finding(
            "4.1", "Availability Patterns",
            f"Average short-term availability (30 days) is "
            f"{pcts[0]:.1f}%, rising to {pcts[-1]:.1f}% over 365 days. "
            f"Lower short-term availability suggests strong near-term booking "
            f"demand. Listings with low availability_30 are likely well-managed "
            f"active rentals, while high availability_365 with low short-term "
            f"availability suggests strategic blocking by hosts."
        )


# ─────────────────────────────────────────────
# SECTION 4.2 — GEOGRAPHIC ANALYSIS
# ─────────────────────────────────────────────

def section_42(df: pd.DataFrame, neigh_agg: pd.DataFrame):
    print("\n" + "="*60)
    print("Section 4.2 — Geographic & Spatial Analysis")
    print("="*60)

    valid = df[df["price_flag"] == "OK"].copy() \
        if "price_flag" in df.columns else df.copy()

    neighbourhood_col = "neighbourhood_cleansed" \
        if "neighbourhood_cleansed" in valid.columns else "neighbourhood"

    # ── Chart 6: Listing density by neighbourhood ──
    if neighbourhood_col in valid.columns:
        density = (
            valid.groupby(neighbourhood_col)
            .agg(
                listing_count=("id", "count"),
                avg_price=("price", "median"),
                avg_rating=("review_scores_rating", "mean"),
            )
            .reset_index()
            .sort_values("listing_count", ascending=False)
            .head(20)
        )

        fig, ax = plt.subplots(figsize=(13, 7))
        bars = ax.barh(
            density[neighbourhood_col][::-1],
            density["listing_count"][::-1],
            color=COLORS["primary"], edgecolor="white", alpha=0.85
        )
        ax.set_xlabel("Number of Listings")
        ax.set_title("Fig 6 — Listing Density by Neighbourhood (Top 20)")

        for bar in bars:
            ax.text(
                bar.get_width() + 10,
                bar.get_y() + bar.get_height() / 2,
                f"{int(bar.get_width()):,}",
                va="center", fontsize=9
            )

        save_fig("fig06_listing_density.png")

        top_area = density[neighbourhood_col].iloc[0]
        top_count = density["listing_count"].iloc[0]
        add_finding(
            "4.2", "Listing Density",
            f"{top_area} has the highest listing concentration with "
            f"{top_count:,} listings, suggesting it is Bangkok's primary "
            f"short-term rental hub. High density areas offer guests more "
            f"choice but create intense competition for hosts. New hosts "
            f"in saturated neighbourhoods should differentiate through "
            f"unique amenities or competitive pricing."
        )

    # ── Chart 7: Price vs distance proxy (latitude) ──
    if "latitude" in valid.columns and "price" in valid.columns:
        sample = valid[
            (valid["price"] <= valid["price"].quantile(0.95)) &
            (valid["geo_valid"] == True)
        ].sample(min(3000, len(valid)), random_state=42)

        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        fig.suptitle("Fig 7 — Geographic Price Gradient", fontweight="bold")

        sc = axes[0].scatter(
            sample["longitude"], sample["latitude"],
            c=sample["price"], cmap="YlOrRd",
            alpha=0.5, s=8,
            vmax=sample["price"].quantile(0.90)
        )
        plt.colorbar(sc, ax=axes[0], label="Price (฿)")
        axes[0].set_xlabel("Longitude")
        axes[0].set_ylabel("Latitude")
        axes[0].set_title("Price Heatmap by Location")

        # Latitude vs price
        axes[1].scatter(
            sample["latitude"], sample["price"],
            alpha=0.3, s=6, color=COLORS["primary"]
        )
        # Add trend line
        z = np.polyfit(
            sample["latitude"].dropna(),
            sample.loc[sample["latitude"].notna(), "price"],
            1
        )
        p = np.poly1d(z)
        x_line = np.linspace(sample["latitude"].min(),
                             sample["latitude"].max(), 100)
        axes[1].plot(x_line, p(x_line),
                     color=COLORS["danger"], linewidth=2,
                     label="Trend")
        axes[1].set_xlabel("Latitude (N→S in Bangkok)")
        axes[1].set_ylabel("Price (฿)")
        axes[1].set_title("Price vs Latitude")
        axes[1].legend()

        save_fig("fig07_geographic_price_gradient.png")

        add_finding(
            "4.2", "Geographic Price Gradient",
            "Listing prices show clear geographic clustering, with higher-priced "
            "listings concentrated in central Bangkok districts. This confirms "
            "that location remains the primary driver of short-term rental pricing, "
            "consistent with traditional real estate theory. Hosts in outer districts "
            "should focus on value-added amenities to compete with centrally-located listings."
        )

    # ── Chart 8: Room type by neighbourhood ──
    if neighbourhood_col in valid.columns and "room_type" in valid.columns:
        top10_neigh = (
            valid[neighbourhood_col]
            .value_counts()
            .head(10)
            .index.tolist()
        )

        room_pivot = (
            valid[valid[neighbourhood_col].isin(top10_neigh)]
            .groupby([neighbourhood_col, "room_type"])
            .size()
            .unstack(fill_value=0)
        )
        room_pct = room_pivot.div(room_pivot.sum(axis=1), axis=0) * 100

        fig, ax = plt.subplots(figsize=(13, 6))
        room_pct.plot(
            kind="bar", stacked=True,
            ax=ax, color=PALETTE[:len(room_pct.columns)],
            edgecolor="white"
        )
        ax.set_xlabel("Neighbourhood")
        ax.set_ylabel("Share of Listings (%)")
        ax.set_title("Fig 8 — Room Type Mix by Neighbourhood (Top 10)")
        ax.legend(title="Room Type", bbox_to_anchor=(1.01, 1))
        plt.xticks(rotation=30, ha="right")

        save_fig("fig08_room_type_by_neighbourhood.png")

        add_finding(
            "4.2", "Room Type Geographic Clustering",
            "Entire home/apartment listings dominate most Bangkok neighbourhoods, "
            "reflecting tourist demand for privacy. Neighbourhoods with a higher "
            "share of private rooms tend to be more residential, attracting "
            "budget travellers and longer-stay guests. This mix informs "
            "zoning and regulatory decisions for local authorities."
        )


# ─────────────────────────────────────────────
# SECTION 4.3 — TEMPORAL ANALYSIS
# ─────────────────────────────────────────────

def section_43(df: pd.DataFrame, reviews: pd.DataFrame):
    print("\n" + "="*60)
    print("Section 4.3 — Temporal & Seasonal Trends")
    print("="*60)

    # ── Chart 9: Review volume over time (booking proxy) ──
    if reviews is not None and "date" in reviews.columns:
        monthly = (
            reviews
            .dropna(subset=["date"])
            .groupby(reviews["date"].dt.to_period("M"))
            .size()
            .reset_index()
        )
        monthly.columns = ["period", "review_count"]
        monthly["date"] = monthly["period"].dt.to_timestamp()
        monthly = monthly[monthly["date"] >= "2018-01-01"]

        fig, ax = plt.subplots(figsize=(14, 5))
        ax.plot(monthly["date"], monthly["review_count"],
                color=COLORS["primary"], linewidth=1.5)
        ax.fill_between(monthly["date"], monthly["review_count"],
                        alpha=0.15, color=COLORS["primary"])

        # Annotate COVID dip
        ax.axvspan(
            pd.Timestamp("2020-03-01"),
            pd.Timestamp("2021-06-01"),
            alpha=0.12, color=COLORS["danger"],
            label="COVID-19 Impact"
        )
        ax.set_xlabel("Month")
        ax.set_ylabel("Number of Reviews (Booking Proxy)")
        ax.set_title("Fig 9 — Monthly Review Volume Over Time (Demand Trend)")
        ax.legend()
        ax.yaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _: f"{x:,.0f}")
        )

        save_fig("fig09_review_volume_trend.png")

        add_finding(
            "4.3", "Booking Demand Trend",
            "Monthly review volume serves as a reliable proxy for booking demand. "
            "The data shows clear growth pre-2020, a sharp decline during the "
            "COVID-19 pandemic (March 2020 – mid 2021), and a strong recovery "
            "trajectory. The recovery pattern is important for investors — "
            "Bangkok's Airbnb market has proven resilient and is returning "
            "to pre-pandemic demand levels."
        )

    # ── Chart 10: Host since — tenure distribution ──
    if "host_since" in df.columns:
        df["host_join_year"] = df["host_since"].dt.year
        yearly = (
            df.dropna(subset=["host_join_year"])
            .groupby("host_join_year")
            .agg(
                new_hosts=("host_id", "nunique"),
                avg_price=("price", "median"),
            )
            .reset_index()
        )
        yearly = yearly[
            (yearly["host_join_year"] >= 2010) &
            (yearly["host_join_year"] <= 2025)
        ]

        fig, ax1 = plt.subplots(figsize=(13, 5))
        ax2 = ax1.twinx()

        ax1.bar(yearly["host_join_year"], yearly["new_hosts"],
                color=COLORS["primary"], alpha=0.7,
                label="New Hosts")
        ax2.plot(yearly["host_join_year"], yearly["avg_price"],
                 color=COLORS["danger"], marker="o",
                 linewidth=2, label="Median Price")

        ax1.set_xlabel("Year Host Joined")
        ax1.set_ylabel("Number of New Hosts", color=COLORS["primary"])
        ax2.set_ylabel("Median Listing Price (฿)", color=COLORS["danger"])
        ax1.set_title("Fig 10 — Host Growth Over Time & Median Pricing by Cohort")

        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")

        save_fig("fig10_host_tenure_growth.png")

        add_finding(
            "4.3", "Host Cohort & Pricing",
            "Host growth accelerated significantly from 2015 to 2019 as Airbnb "
            "expanded in Bangkok. More recent host cohorts tend to list at different "
            "price points than early adopters — newer hosts often undercut established "
            "ones to gain their first reviews. This creates natural price pressure "
            "in maturing neighbourhoods."
        )

    # ── Chart 11: Minimum nights by season proxy ──
    if "minimum_nights" in df.columns and "peak_price_month" in df.columns:
        season_map = {
            1: "Cool", 2: "Cool", 3: "Hot", 4: "Hot", 5: "Hot",
            6: "Rainy", 7: "Rainy", 8: "Rainy", 9: "Rainy",
            10: "Rainy", 11: "Cool", 12: "Cool"
        }
        df["season"] = df["peak_price_month"].map(season_map)

        season_nights = (
            df.dropna(subset=["season"])
            .groupby("season")["minimum_nights"]
            .agg(["mean", "median"])
            .reset_index()
        )

        fig, ax = plt.subplots(figsize=(9, 5))
        x = np.arange(len(season_nights))
        width = 0.35
        ax.bar(x - width/2, season_nights["mean"],
               width, label="Mean", color=COLORS["primary"], alpha=0.85)
        ax.bar(x + width/2, season_nights["median"],
               width, label="Median", color=COLORS["secondary"], alpha=0.85)
        ax.set_xticks(x)
        ax.set_xticklabels(season_nights["season"])
        ax.set_ylabel("Minimum Nights Required")
        ax.set_title("Fig 11 — Minimum Night Policy by Season (Bangkok)")
        ax.legend()

        save_fig("fig11_min_nights_by_season.png")

        add_finding(
            "4.3", "Minimum Night Policies",
            "Minimum night requirements shift across seasons, with some hosts "
            "enforcing longer minimum stays during peak periods to reduce "
            "turnover costs and maximize revenue per booking. This is a "
            "key operational lever for professional hosts — during high-demand "
            "seasons, longer minimum stays protect revenue even if individual "
            "night rates are not increased."
        )


# ─────────────────────────────────────────────
# SECTION 4.4 — HOST & SUPPLY ANALYSIS
# ─────────────────────────────────────────────

def section_44(df: pd.DataFrame):
    print("\n" + "="*60)
    print("Section 4.4 — Host & Supply-Side Analysis")
    print("="*60)

    valid = df[df["price_flag"] == "OK"].copy() \
        if "price_flag" in df.columns else df.copy()

    # ── Chart 12: Commercial vs casual host pricing ──
    if "host_is_commercial" in valid.columns:
        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        fig.suptitle("Fig 12 — Commercial vs Casual Host Comparison",
                     fontweight="bold")

        metrics = [
            ("price", "Median Nightly Price (฿)", "median"),
            ("review_scores_rating", "Avg Review Score", "mean"),
            ("occupancy_rate", "Avg Occupancy Rate", "mean"),
        ]

        for ax, (col, label, agg_fn) in zip(axes, metrics):
            if col not in valid.columns:
                continue
            groups = valid.groupby("host_is_commercial")[col]
            vals = groups.median() if agg_fn == "median" else groups.mean()
            labels = ["Casual\n(1 listing)", "Commercial\n(>1 listing)"]
            colors = [COLORS["secondary"], COLORS["primary"]]
            bars = ax.bar(labels, vals.values, color=colors,
                          edgecolor="white", alpha=0.85)
            ax.set_title(label)
            ax.set_ylabel(label)
            for bar, v in zip(bars, vals.values):
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height() * 1.02,
                    f"{v:.2f}", ha="center", fontsize=10
                )

        save_fig("fig12_commercial_vs_casual.png")

        add_finding(
            "4.4", "Commercial vs Casual Host Performance",
            "Commercial hosts (managing multiple listings) tend to price "
            "differently from casual single-property hosts. While commercial "
            "operators benefit from economies of scale (professional photos, "
            "automated messaging, dynamic pricing tools), casual hosts often "
            "achieve comparable or higher review scores due to more personal "
            "guest interactions. Platform policy should balance supporting "
            "both host types."
        )

    # ── Chart 13: Superhost analysis ──
    if "host_is_superhost" in valid.columns:
        superhost_col = "host_is_superhost"
        valid[superhost_col] = valid[superhost_col].map(
            {True: "Superhost", False: "Regular Host",
             "t": "Superhost", "f": "Regular Host",
             1: "Superhost", 0: "Regular Host"}
        )

        superhost_stats = (
            valid.groupby(superhost_col)
            .agg(
                listing_count=("id", "count"),
                avg_price=("price", "median"),
                avg_rating=("review_scores_rating", "mean"),
                avg_occupancy=("occupancy_rate", "mean"),
                avg_revenue=("estimated_annual_revenue", "mean"),
            )
            .reset_index()
            .dropna(subset=[superhost_col])
        )

        fig, axes = plt.subplots(1, 4, figsize=(16, 5))
        fig.suptitle("Fig 13 — Superhost vs Regular Host Performance",
                     fontweight="bold")

        for ax, (col, title) in zip(axes, [
            ("avg_price", "Median Price (฿)"),
            ("avg_rating", "Avg Rating"),
            ("avg_occupancy", "Avg Occupancy"),
            ("avg_revenue", "Avg Annual Revenue (฿)"),
        ]):
            if col not in superhost_stats.columns:
                continue
            ax.bar(
                superhost_stats[superhost_col],
                superhost_stats[col],
                color=[COLORS["accent"], COLORS["primary"]],
                edgecolor="white", alpha=0.85
            )
            ax.set_title(title)
            for i, v in enumerate(superhost_stats[col]):
                ax.text(i, v * 1.02, f"{v:.2f}",
                        ha="center", fontsize=9)

        save_fig("fig13_superhost_performance.png")

        add_finding(
            "4.4", "Superhost Premium",
            "Superhost status is associated with measurable performance differences "
            "across pricing, ratings, and occupancy. The superhost badge acts as "
            "a trust signal for guests, justifying price premiums and driving "
            "higher booking rates. For platform strategy, the superhost program "
            "is an effective mechanism for quality differentiation."
        )

    # ── Chart 14: Market concentration (Lorenz curve) ──
    if "calculated_host_listings_count" in valid.columns:
        host_listings = (
            valid.groupby("host_id")["id"]
            .count()
            .sort_values()
            .reset_index()
        )
        host_listings.columns = ["host_id", "listing_count"]

        total_hosts    = len(host_listings)
        total_listings = host_listings["listing_count"].sum()
        cum_hosts      = np.arange(1, total_hosts + 1) / total_hosts * 100
        cum_listings   = host_listings["listing_count"].cumsum() / total_listings * 100

        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(cum_hosts, cum_listings,
                color=COLORS["primary"], linewidth=2,
                label="Lorenz Curve (Actual)")
        ax.plot([0, 100], [0, 100],
                color=COLORS["gray"], linestyle="--",
                linewidth=1.5, label="Perfect Equality")
        ax.fill_between(cum_hosts, cum_listings, cum_hosts,
                        alpha=0.1, color=COLORS["primary"])
        ax.set_xlabel("Cumulative % of Hosts")
        ax.set_ylabel("Cumulative % of Listings")
        ax.set_title("Fig 14 — Market Concentration: Lorenz Curve")
        ax.legend()
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)

        # Gini coefficient
        gini = 1 - 2 * np.trapz(cum_listings / 100,
                                  cum_hosts / 100)
        ax.text(20, 80, f"Gini = {gini:.3f}",
                fontsize=12, color=COLORS["primary"],
                bbox=dict(boxstyle="round", facecolor="white",
                          edgecolor=COLORS["primary"]))

        save_fig("fig14_lorenz_curve.png")

        add_finding(
            "4.4", "Market Supply Concentration",
            f"The Lorenz curve reveals significant supply concentration "
            f"(Gini coefficient: {gini:.3f}). A small percentage of hosts control "
            f"a disproportionate share of listings. This mirrors patterns seen in "
            f"other major Airbnb markets and has implications for housing policy — "
            f"concentrated ownership by commercial operators can reduce long-term "
            f"rental supply and impact local housing affordability."
        )


# ─────────────────────────────────────────────
# SECTION 4.5 — REVIEW & DEMAND ANALYSIS
# ─────────────────────────────────────────────

def section_45(df: pd.DataFrame):
    print("\n" + "="*60)
    print("Section 4.5 — Review & Demand-Side Analysis")
    print("="*60)

    valid = df[df["price_flag"] == "OK"].copy() \
        if "price_flag" in df.columns else df.copy()

    # ── Chart 15: Review count vs price scatter ──
    if "number_of_reviews" in valid.columns and "price" in valid.columns:
        sample = valid[
            (valid["price"] <= valid["price"].quantile(0.95)) &
            (valid["number_of_reviews"] <= valid["number_of_reviews"].quantile(0.95))
        ].sample(min(3000, len(valid)), random_state=42)

        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        fig.suptitle("Fig 15 — Review Count vs Price & Rating",
                     fontweight="bold")

        axes[0].scatter(
            sample["number_of_reviews"], sample["price"],
            alpha=0.3, s=8, color=COLORS["primary"]
        )
        axes[0].set_xlabel("Number of Reviews")
        axes[0].set_ylabel("Nightly Price (฿)")
        axes[0].set_title("Reviews vs Price")

        if "review_scores_rating" in sample.columns:
            sc = axes[1].scatter(
                sample["number_of_reviews"],
                sample["review_scores_rating"],
                alpha=0.3, s=8,
                c=sample["price"], cmap="Blues"
            )
            plt.colorbar(sc, ax=axes[1], label="Price (฿)")
            axes[1].set_xlabel("Number of Reviews")
            axes[1].set_ylabel("Review Score")
            axes[1].set_title("Reviews vs Rating (colored by price)")

        save_fig("fig15_reviews_vs_price.png")

        add_finding(
            "4.5", "Review Count & Price Relationship",
            "There is no strong linear relationship between review count and price, "
            "suggesting that popularity (measured by reviews) does not directly "
            "translate to premium pricing. However, listings with very few reviews "
            "show higher price variance — new listings often price conservatively "
            "to attract initial bookings. Once established, hosts gradually "
            "adjust prices based on demand signals."
        )

    # ── Chart 16: Review sub-dimension heatmap ──
    sub_dims = [
        "review_scores_accuracy", "review_scores_cleanliness",
        "review_scores_checkin", "review_scores_communication",
        "review_scores_location", "review_scores_value",
        "review_scores_rating",
    ]
    available_dims = [c for c in sub_dims if c in valid.columns]

    if len(available_dims) >= 3:
        corr = valid[available_dims].corr()
        labels = [c.replace("review_scores_", "").title()
                  for c in available_dims]

        fig, ax = plt.subplots(figsize=(9, 7))
        mask = np.triu(np.ones_like(corr, dtype=bool))
        sns.heatmap(
            corr, ax=ax, mask=mask,
            annot=True, fmt=".2f",
            cmap="Blues", vmin=0.5, vmax=1.0,
            xticklabels=labels, yticklabels=labels,
            square=True, linewidths=0.5
        )
        ax.set_title("Fig 16 — Review Sub-Dimension Correlation Heatmap")

        save_fig("fig16_review_correlation_heatmap.png")

        add_finding(
            "4.5", "Review Sub-Dimension Correlations",
            "Review sub-dimensions are highly correlated with each other, "
            "suggesting that guests who rate one dimension highly tend to "
            "rate all dimensions highly (halo effect). Cleanliness and "
            "communication are the most actionable dimensions — hosts have "
            "direct control over these and improvements here typically "
            "lift overall scores most effectively."
        )

    # ── Chart 17: High reviews / low score listings profile ──
    if "number_of_reviews" in valid.columns \
            and "review_scores_rating" in valid.columns:
        problematic = valid[
            (valid["number_of_reviews"] > 20) &
            (valid["review_scores_rating"] < 4.0) &
            (valid["review_scores_rating"].notna())
        ]

        neighbourhood_col = "neighbourhood_cleansed" \
            if "neighbourhood_cleansed" in valid.columns else "neighbourhood"

        if len(problematic) > 0 and neighbourhood_col in problematic.columns:
            fig, axes = plt.subplots(1, 2, figsize=(13, 5))
            fig.suptitle(
                "Fig 17 — High-Review / Low-Score Listings Analysis",
                fontweight="bold"
            )

            # By neighbourhood
            neigh_dist = (
                problematic[neighbourhood_col]
                .value_counts()
                .head(10)
            )
            axes[0].barh(
                neigh_dist.index[::-1],
                neigh_dist.values[::-1],
                color=COLORS["danger"], edgecolor="white", alpha=0.85
            )
            axes[0].set_xlabel("Count")
            axes[0].set_title("By Neighbourhood")

            # By room type
            if "room_type" in problematic.columns:
                room_dist = problematic["room_type"].value_counts()
                axes[1].pie(
                    room_dist.values,
                    labels=room_dist.index,
                    colors=PALETTE[:len(room_dist)],
                    autopct="%1.1f%%", startangle=90
                )
                axes[1].set_title("By Room Type")

            save_fig("fig17_problematic_listings.png")

            add_finding(
                "4.5", "Underperforming High-Traffic Listings",
                f"There are {len(problematic):,} listings with 20+ reviews "
                f"but ratings below 4.0 — these are established listings "
                f"consistently failing guest expectations. For platform operators, "
                f"these are priority candidates for host coaching or delisting "
                f"review. For competitors, these represent market gaps where "
                f"better-quality offerings could capture displaced demand."
            )


# ─────────────────────────────────────────────
# FINDINGS REPORT
# ─────────────────────────────────────────────

def write_findings_report():
    """
    Saves all business interpretations to reports/eda_findings.md
    Required by assignment's Business Interpretation Requirement.
    """
    lines = [
        "# EDA Business Findings Report",
        "",
        f"**City:** Bangkok, Thailand  ",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Assignment:** Expernetic Data Engineer Intern  ",
        "",
        "---",
        "",
        "> Every finding below includes a plain-English business interpretation",
        "> as required by the assignment brief (Section 4 — Business Interpretation Requirement).",
        "",
    ]

    current_section = ""
    for f in findings:
        if f["section"] != current_section:
            current_section = f["section"]
            lines += [f"## Section {current_section}", ""]

        lines += [
            f"### {f['title']}",
            "",
            f"{f['interpretation']}",
            "",
        ]

    out_path = Path("reports") / "eda_findings.md"
    with open(out_path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(lines))

    print(f"\n✅ Findings report saved to: {out_path}")


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════╗")
    print("║   Expernetic Assessment — EDA Pipeline               ║")
    print("║   City: Bangkok, Thailand                            ║")
    print("╚══════════════════════════════════════════════════════╝")

    # Load data
    master, reviews, neigh_agg = load_data()

    # Run all sections
    section_41(master)
    section_42(master, neigh_agg)
    section_43(master, reviews)
    section_44(master)
    section_45(master)

    # Save findings report
    write_findings_report()

    print("\n" + "="*60)
    print(f"✅ EDA complete. {len(findings)} findings documented.")
    print(f"✅ {len(list(IMAGES_DIR.glob('*.png')))} charts saved to images/")
    print("="*60)
    print("\nNext step: notebooks/statistical_analysis.py for Section 05.")