"""
app.py
------
Section 08 — Open Innovation Challenge
Bangkok Airbnb Market Intelligence — Glassmorphism Dashboard
Theme: Dark Navy Sidebar · Orange Accent · Moderate Glass

Author: Imasha Ranasinghe
Assignment: Expernetic Data Engineer Intern
City: Bangkok, Thailand
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import warnings
from pathlib import Path

from theme import (
    COLORS, CHART_PALETTE, inject_global_css,
    hero_banner, section_header, kpi_row, chart_card_open,
    chart_card_close, insight_box, badge, style_plotly_fig,
)

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Bangkok Airbnb Intelligence",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()

CLEANED_DIR = Path("data/cleaned")


# ─────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────

@st.cache_data(ttl=3600, show_spinner="Loading Bangkok Airbnb data...")
def load_master():
    df = pd.read_csv(CLEANED_DIR / "master_listings.csv", low_memory=False)
    if "price_flag" in df.columns:
        df = df[df["price_flag"] == "OK"].copy()
    df = df[df["price"] > 0].copy()
    for col in ["host_since", "first_review", "last_review"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


@st.cache_data(ttl=3600, show_spinner="Loading reviews...")
def load_reviews():
    path = CLEANED_DIR / "reviews_full_cleaned.csv"
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path, low_memory=False)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df


def neighbourhood_col(df):
    for col in ["neighbourhood_cleansed", "neighbourhood"]:
        if col in df.columns:
            return col
    return None


def format_thb(value):
    if value is None or pd.isna(value):
        return "N/A"
    return f"฿{value:,.0f}"


def plot_config():
    return {
        "displayModeBar": True,
        "modeBarButtonsToRemove": ["pan2d", "lasso2d", "select2d"],
        "displaylogo": False,
    }


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────

NAV_ITEMS = [
    ("overview",     " Market Overview"),
    ("price",        " Price Analysis"),
    ("neighbourhood"," Neighbourhood Intel"),
    ("host",         " Host Analysis"),
    ("review",       " Review Analysis"),
    ("map",          " Geographic Map"),
    ("revenue",      " Revenue Intelligence"),
]


def render_sidebar(df):
    with st.sidebar:
        st.markdown("""
        <div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">
            <div style="width:38px;height:38px;border-radius:10px;
                        background:linear-gradient(135deg,#F97316,#FB923C);
                        display:flex;align-items:center;justify-content:center;
                        font-weight:800;color:white;font-size:16px;">BA</div>
            <div>
                <div style="font-weight:800;font-size:15px;color:white;line-height:1.1;">Bangkok Airbnb</div>
                <div style="font-size:11px;color:#94A3B8;">Market Intelligence</div>
            </div>
        </div>
        <hr style="margin:14px 0 18px 0;">
        """, unsafe_allow_html=True)

        st.markdown(
            '<div style="font-size:11px;font-weight:700;letter-spacing:0.6px;'
            'color:#94A3B8;text-transform:uppercase;margin-bottom:8px;">Navigation</div>',
            unsafe_allow_html=True
        )

        labels = [label for _, label in NAV_ITEMS]
        keys   = [key for key, _ in NAV_ITEMS]

        selected_label = st.radio(
            "Select View", labels, label_visibility="collapsed", key="nav_radio"
        )
        page_key = keys[labels.index(selected_label)]

        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown(
            '<div style="font-size:11px;font-weight:700;letter-spacing:0.6px;'
            'color:#94A3B8;text-transform:uppercase;margin-bottom:8px;">Filters</div>',
            unsafe_allow_html=True
        )

        room_types = ["All"] + sorted(df["room_type"].dropna().unique().tolist())
        selected_room = st.selectbox("Room Type", room_types, index=0)

        price_min = int(df["price"].min())
        price_max = int(df["price"].quantile(0.95))
        price_range = st.slider(
            "Price Range (฿/night)",
            min_value=price_min, max_value=price_max,
            value=(price_min, price_max), step=100,
        )

        ncol = neighbourhood_col(df)
        if ncol:
            neighbourhoods = ["All"] + sorted(df[ncol].dropna().unique().tolist())
            selected_neigh = st.selectbox("Neighbourhood", neighbourhoods, index=0)
        else:
            selected_neigh = "All"

        show_superhost = st.checkbox("Superhost only", value=False)

        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown(
            '<div style="font-size:11px;font-weight:700;letter-spacing:0.6px;'
            'color:#94A3B8;text-transform:uppercase;margin-bottom:10px;">Dataset</div>',
            unsafe_allow_html=True
        )

        c1, c2 = st.columns(2)
        with c1:
            st.metric("Listings", f"{len(df):,}")
        with c2:
            st.metric("Median", format_thb(df["price"].median()))

        st.markdown(
            '<div style="margin-top:24px;padding-top:14px;border-top:1px solid rgba(255,255,255,0.08);'
            'font-size:11px;color:#64748B;line-height:1.6;">'
            '<b style="color:#CBD5E1;">Expernetic Assessment</b><br>'
            'Imasha Ranasinghe<br>City: Bangkok, Thailand</div>',
            unsafe_allow_html=True
        )

    return page_key, selected_room, price_range, selected_neigh, show_superhost


def apply_filters(df, selected_room, price_range, selected_neigh, show_superhost):
    filtered = df.copy()
    if selected_room != "All":
        filtered = filtered[filtered["room_type"] == selected_room]
    filtered = filtered[
        (filtered["price"] >= price_range[0]) & (filtered["price"] <= price_range[1])
    ]
    ncol = neighbourhood_col(filtered)
    if selected_neigh != "All" and ncol:
        filtered = filtered[filtered[ncol] == selected_neigh]
    if show_superhost and "host_is_superhost" in filtered.columns:
        filtered = filtered[filtered["host_is_superhost"].isin([True, "t", 1, "True"])]
    return filtered


# ─────────────────────────────────────────────
# PAGE 1 — MARKET OVERVIEW
# ─────────────────────────────────────────────

def page_market_overview(df, filtered):
    hero_banner(
        "Live Market Snapshot",
        "Bangkok Airbnb",
        "Market Intelligence",
        f"Real-time analytics across {len(filtered):,} active listings · "
        f"Filtered from {len(df):,} total properties citywide."
    )

    avg_rating = filtered["review_scores_rating"].mean() if "review_scores_rating" in filtered.columns else None
    avg_occ = filtered["occupancy_rate"].mean() * 100 if "occupancy_rate" in filtered.columns else None
    avg_rev = filtered["estimated_annual_revenue"].mean() if "estimated_annual_revenue" in filtered.columns else None
    total_hosts = filtered["host_id"].nunique() if "host_id" in filtered.columns else 0

    kpi_row([
        {"icon": "🏠", "icon_color": "orange", "label": "Total Listings", "value": f"{len(filtered):,}"},
        {"icon": "💰", "icon_color": "navy", "label": "Median Price/Night", "value": format_thb(filtered["price"].median())},
        {"icon": "⭐", "icon_color": "green", "label": "Avg Rating", "value": f"{avg_rating:.2f}" if avg_rating else "N/A"},
        {"icon": "📈", "icon_color": "blue", "label": "Avg Occupancy", "value": f"{avg_occ:.1f}%" if avg_occ else "N/A"},
        {"icon": "👤", "icon_color": "orange", "label": "Unique Hosts", "value": f"{total_hosts:,}"},
    ])

    superhost_pct = filtered["host_is_superhost"].isin([True, "t", 1, "True"]).mean() * 100 \
        if "host_is_superhost" in filtered.columns else 0
    commercial_pct = filtered["host_is_commercial"].isin([True, 1]).mean() * 100 \
        if "host_is_commercial" in filtered.columns else 0
    total_reviews = filtered["number_of_reviews"].sum() if "number_of_reviews" in filtered.columns else 0

    kpi_row([
        {"icon": "💵", "icon_color": "green", "label": "Avg Annual Revenue", "value": format_thb(avg_rev) if avg_rev else "N/A"},
        {"icon": "🏆", "icon_color": "orange", "label": "Superhost Share", "value": f"{superhost_pct:.1f}%"},
        {"icon": "🏢", "icon_color": "navy", "label": "Commercial Hosts", "value": f"{commercial_pct:.1f}%"},
        {"icon": "💬", "icon_color": "blue", "label": "Total Reviews", "value": f"{total_reviews:,}"},
    ])

    section_header("BREAKDOWN", "Supply & Pricing Snapshot")
    col1, col2 = st.columns(2)

    with col1:
        chart_card_open("Listing Mix by Room Type", "Share of active inventory")
        room_dist = filtered["room_type"].value_counts()
        fig = px.pie(
            values=room_dist.values, names=room_dist.index,
            color_discrete_sequence=CHART_PALETTE, hole=0.55,
        )
        fig.update_traces(textfont_size=12, marker=dict(line=dict(color="white", width=2)))
        st.plotly_chart(style_plotly_fig(fig, 330), use_container_width=True, config=plot_config())
        chart_card_close()

    with col2:
        chart_card_open("Nightly Price Distribution", "95th percentile capped")
        prices_capped = filtered[filtered["price"] <= filtered["price"].quantile(0.95)]["price"]
        fig = px.histogram(
            prices_capped, nbins=50,
            labels={"value": "Price (฿)", "count": "Listings"},
            color_discrete_sequence=[COLORS["orange_500"]],
        )
        fig.add_vline(x=prices_capped.median(), line_dash="dash", line_color=COLORS["navy_900"],
                      annotation_text=f"Median {format_thb(prices_capped.median())}")
        fig.update_layout(showlegend=False)
        st.plotly_chart(style_plotly_fig(fig, 330), use_container_width=True, config=plot_config())
        chart_card_close()

    insight_box(
        f"<b>Market Insight:</b> The Bangkok Airbnb market has {len(filtered):,} active listings "
        f"with a median price of {format_thb(filtered['price'].median())}/night. "
        f"Entire home/apt listings dominate the supply mix, and "
        f"{commercial_pct:.1f}% of listings are managed by commercial operators "
        f"running multiple properties.",
        icon="💡"
    )


# ─────────────────────────────────────────────
# PAGE 2 — PRICE ANALYSIS
# ─────────────────────────────────────────────

def page_price_analysis(df, filtered):
    hero_banner(
        "Pricing Intelligence",
        "Price Analysis",
        "& Positioning",
        "Understand how nightly rates vary by room type, capacity, neighbourhood, and day of week."
    )

    col1, col2 = st.columns(2)

    with col1:
        chart_card_open("Price Distribution by Room Type", "Box plot, 95th percentile capped")
        price_capped = filtered[filtered["price"] <= filtered["price"].quantile(0.95)]
        fig = px.box(
            price_capped, x="room_type", y="price", color="room_type",
            color_discrete_sequence=CHART_PALETTE,
            labels={"price": "Price (฿)", "room_type": ""},
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(style_plotly_fig(fig, 380), use_container_width=True, config=plot_config())
        chart_card_close()

    with col2:
        chart_card_open("Price vs Review Score", "Trend line via LOWESS smoothing")
        sample = filtered[
            (filtered["price"] <= filtered["price"].quantile(0.95)) &
            (filtered["review_scores_rating"].notna())
        ].sample(min(2000, len(filtered)), random_state=42)
        fig = px.scatter(
            sample, x="review_scores_rating", y="price", color="room_type",
            labels={"review_scores_rating": "Review Score", "price": "Price (฿)"},
            color_discrete_sequence=CHART_PALETTE, opacity=0.5, trendline="lowess",
        )
        st.plotly_chart(style_plotly_fig(fig, 380), use_container_width=True, config=plot_config())
        chart_card_close()

    ncol = neighbourhood_col(filtered)
    if ncol:
        section_header("LOCATION", "Neighbourhood Price Ranking")
        chart_card_open("Top 20 Neighbourhoods by Median Price")
        neigh_price = (
            filtered.groupby(ncol)
            .agg(median_price=("price", "median"), listing_count=("id", "count"))
            .reset_index().sort_values("median_price", ascending=False).head(20)
        )
        fig = px.bar(
            neigh_price, x=ncol, y="median_price",
            color="median_price", color_continuous_scale=["#FED7AA", "#F97316", "#1E2A4A"],
            labels={ncol: "", "median_price": "Median Price (฿)"}, text="median_price",
        )
        fig.update_traces(texttemplate="฿%{text:,.0f}", textposition="outside")
        fig.update_layout(xaxis_tickangle=-45, coloraxis_showscale=False)
        st.plotly_chart(style_plotly_fig(fig, 430), use_container_width=True, config=plot_config())
        chart_card_close()

    if "weekend_price_premium_pct" in filtered.columns:
        section_header("TIMING", "Weekend Price Premium")
        col1, col2 = st.columns(2)

        with col1:
            chart_card_open("Weekend Premium Distribution")
            premiums = filtered["weekend_price_premium_pct"].dropna()
            premiums = premiums[premiums.between(-100, 200)]
            fig = px.histogram(
                premiums, nbins=45,
                labels={"value": "Weekend Premium (%)", "count": "Listings"},
                color_discrete_sequence=[COLORS["orange_400"]],
            )
            fig.add_vline(x=0, line_dash="dash", line_color=COLORS["danger"])
            fig.add_vline(x=premiums.median(), line_dash="dot", line_color=COLORS["navy_900"],
                          annotation_text=f"Median {premiums.median():.1f}%")
            fig.update_layout(showlegend=False)
            st.plotly_chart(style_plotly_fig(fig, 350), use_container_width=True, config=plot_config())
            chart_card_close()

        with col2:
            if "avg_price_weekend" in filtered.columns and "avg_price_weekday" in filtered.columns:
                chart_card_open("Weekend vs Weekday by Room Type")
                weekend_by_room = (
                    filtered.groupby("room_type")
                    .agg(avg_weekend=("avg_price_weekend", "mean"), avg_weekday=("avg_price_weekday", "mean"))
                    .reset_index().dropna()
                )
                fig = go.Figure()
                fig.add_trace(go.Bar(name="Weekend", x=weekend_by_room["room_type"],
                                     y=weekend_by_room["avg_weekend"], marker_color=COLORS["orange_500"]))
                fig.add_trace(go.Bar(name="Weekday", x=weekend_by_room["room_type"],
                                     y=weekend_by_room["avg_weekday"], marker_color=COLORS["navy_700"]))
                fig.update_layout(barmode="group", yaxis_title="Avg Price (฿)")
                st.plotly_chart(style_plotly_fig(fig, 350), use_container_width=True, config=plot_config())
                chart_card_close()


# ─────────────────────────────────────────────
# PAGE 3 — NEIGHBOURHOOD INTELLIGENCE
# ─────────────────────────────────────────────

def page_neighbourhood(df, filtered):
    hero_banner(
        "Location Intelligence",
        "Neighbourhood",
        "Scorecards",
        "Compare price, occupancy, ratings, and investment potential across Bangkok neighbourhoods."
    )

    ncol = neighbourhood_col(filtered)
    if not ncol:
        st.warning("Neighbourhood data not available.")
        return

    neigh_stats = (
        filtered.groupby(ncol)
        .agg(
            listing_count=("id", "count"), median_price=("price", "median"),
            avg_rating=("review_scores_rating", "mean"), avg_occupancy=("occupancy_rate", "mean"),
            avg_revenue=("estimated_annual_revenue", "mean"),
            pct_entire_home=("room_type", lambda x: (x == "Entire Home/Apt").mean() * 100),
        ).reset_index().dropna(subset=["median_price"])
    )
    neigh_stats["avg_occupancy_pct"] = (neigh_stats["avg_occupancy"] * 100).round(1)

    section_header("SCORECARD", "Full Neighbourhood Comparison")
    chart_card_open("Neighbourhood Metrics", "Sorted by listing volume")

    display_cols = {
        ncol: "Neighbourhood", "listing_count": "Listings", "median_price": "Median Price (฿)",
        "avg_rating": "Avg Rating", "avg_occupancy_pct": "Avg Occupancy %",
        "avg_revenue": "Avg Annual Revenue (฿)", "pct_entire_home": "% Entire Home",
    }
    display_df = neigh_stats[list(display_cols.keys())].rename(columns=display_cols) \
        .sort_values("Listings", ascending=False)
    display_df["Median Price (฿)"] = display_df["Median Price (฿)"].apply(lambda x: f"฿{x:,.0f}")
    display_df["Avg Annual Revenue (฿)"] = display_df["Avg Annual Revenue (฿)"].apply(
        lambda x: f"฿{x:,.0f}" if pd.notna(x) else "N/A")
    display_df["Avg Rating"] = display_df["Avg Rating"].apply(lambda x: f"{x:.2f}" if pd.notna(x) else "N/A")
    display_df["% Entire Home"] = display_df["% Entire Home"].apply(lambda x: f"{x:.1f}%")
    display_df["Avg Occupancy %"] = display_df["Avg Occupancy %"].apply(lambda x: f"{x:.1f}%")

    st.dataframe(display_df, use_container_width=True, height=340)
    chart_card_close()

    section_header("COMPARISON", "Price vs Occupancy vs Rating")
    chart_card_open("Bubble size = listing count")
    fig = px.scatter(
        neigh_stats.dropna(subset=["median_price", "avg_occupancy_pct", "avg_rating"]),
        x="median_price", y="avg_occupancy_pct", size="listing_count", color="avg_rating",
        hover_name=ncol,
        labels={"median_price": "Median Price (฿)", "avg_occupancy_pct": "Avg Occupancy (%)",
                "avg_rating": "Avg Rating", "listing_count": "Listings"},
        color_continuous_scale=["#FED7AA", "#F97316", "#1E2A4A"], size_max=48,
    )
    st.plotly_chart(style_plotly_fig(fig, 480), use_container_width=True, config=plot_config())
    chart_card_close()

    section_header("OPPORTUNITY", "Investment Score by Neighbourhood")
    chart_card_open("Score = 40% occupancy + 40% revenue potential + 20% rating")
    neigh_stats["opportunity_score"] = (
        (neigh_stats["avg_occupancy_pct"].fillna(0) / 100 * 40) +
        (neigh_stats["avg_revenue"].fillna(0) / neigh_stats["avg_revenue"].max() * 40) +
        (neigh_stats["avg_rating"].fillna(0) / 5.0 * 20)
    ).round(2)
    top_opps = neigh_stats.nlargest(15, "opportunity_score")
    fig = px.bar(
        top_opps, x="opportunity_score", y=ncol, orientation="h",
        color="opportunity_score", color_continuous_scale=["#FED7AA", "#F97316", "#1E2A4A"],
        labels={"opportunity_score": "Opportunity Score", ncol: ""}, text="opportunity_score",
    )
    fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    fig.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
    st.plotly_chart(style_plotly_fig(fig, 480), use_container_width=True, config=plot_config())
    chart_card_close()


# ─────────────────────────────────────────────
# PAGE 4 — HOST ANALYSIS
# ─────────────────────────────────────────────

def page_host_analysis(df, filtered):
    hero_banner(
        "Supply-Side Intelligence",
        "Host &",
        "Operator Analysis",
        "Understand who controls Bangkok's Airbnb supply — casual hosts vs commercial operators."
    )

    col1, col2 = st.columns(2)
    with col1:
        if "host_is_commercial" in filtered.columns:
            chart_card_open("Commercial vs Casual Hosts")
            host_type = filtered["host_is_commercial"].map(
                {True: "Commercial (>1 listing)", False: "Casual (1 listing)",
                 1: "Commercial (>1 listing)", 0: "Casual (1 listing)"}
            ).value_counts()
            fig = px.pie(values=host_type.values, names=host_type.index,
                        color_discrete_sequence=[COLORS["navy_700"], COLORS["orange_500"]], hole=0.55)
            st.plotly_chart(style_plotly_fig(fig, 330), use_container_width=True, config=plot_config())
            chart_card_close()

    with col2:
        if "host_is_superhost" in filtered.columns:
            chart_card_open("Superhost vs Regular Host")
            sh = filtered["host_is_superhost"].map(
                {True: "Superhost", False: "Regular", "t": "Superhost", "f": "Regular",
                 1: "Superhost", 0: "Regular"}).value_counts()
            fig = px.pie(values=sh.values, names=sh.index,
                        color_discrete_sequence=[COLORS["orange_400"], COLORS["slate_400"]], hole=0.55)
            st.plotly_chart(style_plotly_fig(fig, 330), use_container_width=True, config=plot_config())
            chart_card_close()

    if "host_is_superhost" in filtered.columns:
        section_header("PERFORMANCE", "Superhost vs Regular: Head-to-Head")

        filtered["host_label"] = filtered["host_is_superhost"].map(
            {True: "Superhost", False: "Regular", "t": "Superhost", "f": "Regular", 1: "Superhost", 0: "Regular"})
        metrics = {"price": "Median Price (฿)", "review_scores_rating": "Avg Rating",
                  "occupancy_rate": "Avg Occupancy", "estimated_annual_revenue": "Avg Annual Revenue (฿)"}
        available_metrics = {k: v for k, v in metrics.items() if k in filtered.columns}
        perf = filtered.groupby("host_label")[list(available_metrics.keys())].mean().reset_index()

        cards = []
        for metric, label in available_metrics.items():
            vals = perf.set_index("host_label")[metric]
            super_val = vals.get("Superhost", 0)
            regular_val = vals.get("Regular", 0)
            delta = (super_val - regular_val) / regular_val * 100 if regular_val else 0
            if metric in ["price", "estimated_annual_revenue"]:
                display = format_thb(super_val)
            elif metric == "occupancy_rate":
                display = f"{super_val * 100:.1f}%"
            else:
                display = f"{super_val:.3f}"
            cards.append({
                "icon": "🏆", "icon_color": "orange", "label": f"Superhost {label}", "value": display,
                "delta": f"{delta:+.1f}% vs Regular",
                "delta_direction": "up" if delta > 0 else "down" if delta < 0 else "flat",
            })
        kpi_row(cards)

    col1, col2 = st.columns(2)
    with col1:
        if "host_tenure_years" in filtered.columns:
            chart_card_open("Host Tenure Distribution")
            tenure = filtered["host_tenure_years"].dropna()
            tenure = tenure[tenure.between(0, 15)]
            fig = px.histogram(tenure, nbins=28, labels={"value": "Years on Platform", "count": "Hosts"},
                              color_discrete_sequence=[COLORS["navy_700"]])
            fig.update_layout(showlegend=False)
            st.plotly_chart(style_plotly_fig(fig, 350), use_container_width=True, config=plot_config())
            chart_card_close()

    with col2:
        if "calculated_host_listings_count" in filtered.columns:
            chart_card_open("Host Portfolio Size")
            portfolio = filtered["calculated_host_listings_count"].dropna()
            bins = [1, 2, 3, 6, 11, 51, portfolio.max() + 1]
            labels = ["1", "2", "3–5", "6–10", "11–50", "50+"]
            binned = pd.cut(portfolio, bins=bins, labels=labels, right=False).value_counts().sort_index()
            fig = px.bar(x=binned.index.astype(str), y=binned.values,
                        labels={"x": "Listings per Host", "y": "Listings"},
                        color=binned.values, color_continuous_scale=["#FED7AA", "#F97316"], text=binned.values)
            fig.update_traces(texttemplate="%{text:,}", textposition="outside")
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(style_plotly_fig(fig, 350), use_container_width=True, config=plot_config())
            chart_card_close()


# ─────────────────────────────────────────────
# PAGE 5 — REVIEW ANALYSIS
# ─────────────────────────────────────────────

def page_review_analysis(df, filtered, reviews):
    hero_banner(
        "Guest Sentiment",
        "Review &",
        "Demand Analysis",
        "Track satisfaction trends, demand signals, and quality patterns across guest reviews."
    )

    col1, col2 = st.columns(2)
    with col1:
        if "review_scores_rating" in filtered.columns:
            chart_card_open("Overall Rating Distribution")
            ratings = filtered["review_scores_rating"].dropna()
            fig = px.histogram(ratings, nbins=40, labels={"value": "Rating", "count": "Listings"},
                              color_discrete_sequence=[COLORS["orange_500"]])
            fig.add_vline(x=ratings.median(), line_dash="dash", line_color=COLORS["navy_900"],
                         annotation_text=f"Median {ratings.median():.2f}")
            fig.update_layout(showlegend=False)
            st.plotly_chart(style_plotly_fig(fig, 350), use_container_width=True, config=plot_config())
            chart_card_close()

    with col2:
        sub_dims = ["review_scores_cleanliness", "review_scores_location", "review_scores_communication",
                   "review_scores_checkin", "review_scores_accuracy", "review_scores_value"]
        available = [c for c in sub_dims if c in filtered.columns]
        if available:
            chart_card_open("Review Sub-Dimension Radar")
            means = filtered[available].mean()
            labels = [c.replace("review_scores_", "").title() for c in available]
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=means.values.tolist() + [means.values[0]], theta=labels + [labels[0]],
                fill="toself", fillcolor="rgba(249,115,22,0.18)",
                line=dict(color=COLORS["orange_500"], width=2),
            ))
            fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[4.0, 5.0])), showlegend=False)
            st.plotly_chart(style_plotly_fig(fig, 350), use_container_width=True, config=plot_config())
            chart_card_close()

    if not reviews.empty and "date" in reviews.columns:
        section_header("DEMAND", "Review Volume Trend")
        chart_card_open("Monthly Review Volume", "Proxy for booking demand")
        monthly = reviews.dropna(subset=["date"]).groupby(reviews["date"].dt.to_period("M")).size().reset_index()
        monthly.columns = ["period", "count"]
        monthly["date"] = monthly["period"].dt.to_timestamp()
        monthly = monthly[monthly["date"] >= "2018-01-01"]
        fig = px.area(monthly, x="date", y="count", labels={"date": "Month", "count": "Reviews"},
                      color_discrete_sequence=[COLORS["orange_500"]])
        fig.add_vrect(x0="2020-03-01", x1="2021-06-01", fillcolor=COLORS["danger"], opacity=0.1,
                     annotation_text="COVID-19", annotation_position="top left")
        st.plotly_chart(style_plotly_fig(fig, 400), use_container_width=True, config=plot_config())
        chart_card_close()

    if "number_of_reviews" in filtered.columns and "review_scores_rating" in filtered.columns:
        section_header("CORRELATION", "Review Count vs Rating")
        chart_card_open("Bubble size = price")
        sample = filtered[filtered["price"] <= filtered["price"].quantile(0.95)] \
            .sample(min(3000, len(filtered)), random_state=42).dropna(subset=["review_scores_rating"])
        fig = px.scatter(
            sample, x="number_of_reviews", y="review_scores_rating", color="room_type", size="price",
            labels={"number_of_reviews": "Reviews", "review_scores_rating": "Rating"},
            color_discrete_sequence=CHART_PALETTE, opacity=0.5,
        )
        st.plotly_chart(style_plotly_fig(fig, 400), use_container_width=True, config=plot_config())
        chart_card_close()


# ─────────────────────────────────────────────
# PAGE 6 — GEOGRAPHIC MAP
# ─────────────────────────────────────────────

def page_geographic_map(df, filtered):
    hero_banner(
        "Spatial Intelligence",
        "Geographic",
        "Distribution",
        "Explore listing density, pricing, and quality across Bangkok's neighbourhoods on the map."
    )

    if "latitude" not in filtered.columns or "longitude" not in filtered.columns:
        st.warning("Location data not available.")
        return

    chart_card_open("Map Controls")
    col1, col2, col3 = st.columns(3)
    with col1:
        color_by = st.selectbox("Color listings by",
                                ["price", "review_scores_rating", "occupancy_rate", "room_type"])
    with col2:
        max_points = st.slider("Max points on map", 500, 5000, 2000, 500)
    with col3:
        map_style = st.selectbox("Map style", ["open-street-map", "carto-positron", "carto-darkmatter"])
    chart_card_close()

    map_df = filtered[filtered["geo_valid"] == True if "geo_valid" in filtered.columns
                      else filtered["latitude"].notna()].copy()
    map_df = map_df.dropna(subset=["latitude", "longitude"])
    map_df = map_df[map_df["latitude"].between(13.0, 14.5) & map_df["longitude"].between(100.0, 101.5)]
    if len(map_df) > max_points:
        map_df = map_df.sample(max_points, random_state=42)
    if color_by == "price":
        map_df = map_df[map_df["price"] <= map_df["price"].quantile(0.95)]
    if map_df.empty:
        st.warning("No valid map data available.")
        return

    chart_card_open(f"Listings by {color_by.replace('_', ' ').title()}")
    if color_by == "room_type":
        fig = px.scatter_mapbox(
            map_df, lat="latitude", lon="longitude", color="room_type",
            hover_data=["price", "room_type"], zoom=11, center={"lat": 13.75, "lon": 100.5},
            mapbox_style=map_style, color_discrete_sequence=CHART_PALETTE, opacity=0.75,
        )
    else:
        fig = px.scatter_mapbox(
            map_df, lat="latitude", lon="longitude", color=color_by,
            hover_data=["price", "room_type"], zoom=11, center={"lat": 13.75, "lon": 100.5},
            mapbox_style=map_style, color_continuous_scale=["#FED7AA", "#F97316", "#1E2A4A"], opacity=0.75,
        )
    fig.update_layout(height=600, margin={"r": 0, "t": 0, "l": 0, "b": 0})
    st.plotly_chart(fig, use_container_width=True, config=plot_config())
    chart_card_close()

    ncol = neighbourhood_col(map_df)
    cards = [
        {"icon": "📍", "icon_color": "orange", "label": "Listings Shown", "value": f"{len(map_df):,}"},
        {"icon": "💰", "icon_color": "navy", "label": "Median Price", "value": format_thb(map_df["price"].median())},
    ]
    if ncol:
        cards.append({"icon": "🗺️", "icon_color": "blue", "label": "Neighbourhoods", "value": f"{map_df[ncol].nunique():,}"})
    kpi_row(cards)


# ─────────────────────────────────────────────
# PAGE 7 — REVENUE INTELLIGENCE
# ─────────────────────────────────────────────

def page_revenue_intelligence(df, filtered):
    hero_banner(
        "Investment Intelligence",
        "Revenue",
        "Performance",
        "Estimate earning potential and identify the highest-yield opportunities across the city."
    )

    if "estimated_annual_revenue" not in filtered.columns:
        st.warning("Revenue data not available.")
        return

    rev_df = filtered.dropna(subset=["estimated_annual_revenue"])
    rev_df = rev_df[rev_df["estimated_annual_revenue"] > 0]
    avg_occ = rev_df["occupancy_rate"].mean() * 100 if "occupancy_rate" in rev_df.columns else 0

    kpi_row([
        {"icon": "💵", "icon_color": "green", "label": "Median Annual Revenue", "value": format_thb(rev_df["estimated_annual_revenue"].median())},
        {"icon": "📊", "icon_color": "orange", "label": "Avg Annual Revenue", "value": format_thb(rev_df["estimated_annual_revenue"].mean())},
        {"icon": "🏆", "icon_color": "navy", "label": "Top 10% Revenue", "value": format_thb(rev_df["estimated_annual_revenue"].quantile(0.90))},
        {"icon": "📈", "icon_color": "blue", "label": "Avg Occupancy", "value": f"{avg_occ:.1f}%"},
    ])

    col1, col2 = st.columns(2)
    with col1:
        chart_card_open("Revenue by Room Type")
        rev_by_room = rev_df.groupby("room_type")["estimated_annual_revenue"].agg(["mean", "median"]).reset_index()
        fig = go.Figure()
        fig.add_trace(go.Bar(name="Mean", x=rev_by_room["room_type"], y=rev_by_room["mean"], marker_color=COLORS["navy_700"]))
        fig.add_trace(go.Bar(name="Median", x=rev_by_room["room_type"], y=rev_by_room["median"], marker_color=COLORS["orange_500"]))
        fig.update_layout(barmode="group", yaxis_title="Revenue (฿)")
        st.plotly_chart(style_plotly_fig(fig, 380), use_container_width=True, config=plot_config())
        chart_card_close()

    with col2:
        chart_card_open("Annual Revenue Distribution")
        rev_capped = rev_df[rev_df["estimated_annual_revenue"] <= rev_df["estimated_annual_revenue"].quantile(0.95)]["estimated_annual_revenue"]
        fig = px.histogram(rev_capped, nbins=50, labels={"value": "Annual Revenue (฿)", "count": "Listings"},
                          color_discrete_sequence=[COLORS["orange_400"]])
        fig.add_vline(x=rev_capped.median(), line_dash="dash", line_color=COLORS["navy_900"],
                     annotation_text=f"Median {format_thb(rev_capped.median())}")
        fig.update_layout(showlegend=False)
        st.plotly_chart(style_plotly_fig(fig, 380), use_container_width=True, config=plot_config())
        chart_card_close()

    ncol = neighbourhood_col(rev_df)
    if ncol:
        section_header("LOCATION", "Revenue by Neighbourhood")
        chart_card_open("Top 15 by average annual revenue")
        rev_neigh = (
            rev_df.groupby(ncol)["estimated_annual_revenue"].agg(["mean", "count"]).reset_index()
            .rename(columns={"mean": "avg_revenue", "count": "listings"})
            .query("listings >= 5").sort_values("avg_revenue", ascending=False).head(15)
        )
        fig = px.bar(rev_neigh, x=ncol, y="avg_revenue", color="avg_revenue",
                    color_continuous_scale=["#FED7AA", "#F97316", "#1E2A4A"], text="avg_revenue",
                    labels={ncol: "", "avg_revenue": "Avg Annual Revenue (฿)"})
        fig.update_traces(texttemplate="฿%{text:,.0f}", textposition="outside")
        fig.update_layout(xaxis_tickangle=-45, coloraxis_showscale=False)
        st.plotly_chart(style_plotly_fig(fig, 450), use_container_width=True, config=plot_config())
        chart_card_close()

    section_header("SWEET SPOT", "Price vs Occupancy vs Revenue")
    if "occupancy_rate" in rev_df.columns:
        chart_card_open("Color & size = annual revenue")
        sample = rev_df.sample(min(3000, len(rev_df)), random_state=42)
        fig = px.scatter(
            sample, x="price", y="occupancy_rate", color="estimated_annual_revenue", size="estimated_annual_revenue",
            labels={"price": "Nightly Price (฿)", "occupancy_rate": "Occupancy Rate", "estimated_annual_revenue": "Revenue (฿)"},
            color_continuous_scale=["#FED7AA", "#F97316", "#1E2A4A"], opacity=0.65, size_max=20,
        )
        st.plotly_chart(style_plotly_fig(fig, 450), use_container_width=True, config=plot_config())
        chart_card_close()

        insight_box(
            "<b>Revenue Sweet Spot:</b> The highest-revenue listings are not always the most expensive. "
            "Listings with moderate pricing and high occupancy often outperform luxury listings with low "
            "occupancy — suggesting optimal pricing sits below the market cap, not at it.",
            icon="💡"
        )


# ─────────────────────────────────────────────
# MAIN APP
# ─────────────────────────────────────────────

def main():
    df = load_master()
    reviews = load_reviews()

    page_key, selected_room, price_range, selected_neigh, show_superhost = render_sidebar(df)
    filtered = apply_filters(df, selected_room, price_range, selected_neigh, show_superhost)

    if page_key == "overview":
        page_market_overview(df, filtered)
    elif page_key == "price":
        page_price_analysis(df, filtered)
    elif page_key == "neighbourhood":
        page_neighbourhood(df, filtered)
    elif page_key == "host":
        page_host_analysis(df, filtered)
    elif page_key == "review":
        page_review_analysis(df, filtered, reviews)
    elif page_key == "map":
        page_geographic_map(df, filtered)
    elif page_key == "revenue":
        page_revenue_intelligence(df, filtered)
    else:
        st.error(f"Unknown page key: {page_key}")


if __name__ == "__main__":
    main()