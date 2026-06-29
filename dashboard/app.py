"""
app.py
------
Section 08 — Open Innovation Challenge
Interactive Market Intelligence Dashboard
Airbnb Bangkok Analytics — Expernetic Assessment

Features:
  - Market Overview KPIs
  - Price Analysis
  - Neighbourhood Intelligence
  - Host & Supply Analysis
  - Review & Sentiment Analysis
  - Geographic Map
  - Revenue Intelligence

Run with: streamlit run dashboard/app.py

Author: Imasha Ranasinghe
Assignment: Expernetic Data Engineer Intern
City: Bangkok, Thailand
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
from pathlib import Path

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

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────

st.markdown("""
<style>
    /* Main background */
    .main { background-color: #F8FAFC; }

    /* Metric cards */
    div[data-testid="metric-container"] {
        background-color: white;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }

    /* Metric label */
    div[data-testid="metric-container"] label {
        color: #64748B;
        font-size: 13px;
        font-weight: 500;
    }

    /* Metric value */
    div[data-testid="metric-container"] div[data-testid="metric-value"] {
        color: #1E293B;
        font-size: 24px;
        font-weight: 700;
    }

    /* Section headers */
    .section-header {
        background: linear-gradient(135deg, #2563EB, #1D4ED8);
        color: white;
        padding: 12px 20px;
        border-radius: 10px;
        font-size: 18px;
        font-weight: 600;
        margin: 20px 0 15px 0;
    }

    /* Insight boxes */
    .insight-box {
        background: #EFF6FF;
        border-left: 4px solid #2563EB;
        padding: 12px 16px;
        border-radius: 0 8px 8px 0;
        margin: 10px 0;
        font-size: 14px;
        color: #1E293B;
    }

    /* Warning boxes */
    .warning-box {
        background: #FFF7ED;
        border-left: 4px solid #F59E0B;
        padding: 12px 16px;
        border-radius: 0 8px 8px 0;
        margin: 10px 0;
        font-size: 14px;
        color: #1E293B;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #1E293B;
    }
    section[data-testid="stSidebar"] * {
        color: white !important;
    }

    /* Hide streamlit branding */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────

CLEANED_DIR = Path("data/cleaned")


@st.cache_data(ttl=3600, show_spinner="Loading Bangkok Airbnb data...")
def load_master():
    df = pd.read_csv(
        CLEANED_DIR / "master_listings.csv",
        low_memory=False
    )
    if "price_flag" in df.columns:
        df = df[df["price_flag"] == "OK"].copy()
    df = df[df["price"] > 0].copy()
    date_cols = ["host_since", "first_review", "last_review"]
    for col in date_cols:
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


@st.cache_data(ttl=3600)
def load_neighbourhood_agg():
    path = CLEANED_DIR / "neighbourhood_aggregates.csv"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


# ─────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────

def neighbourhood_col(df):
    for col in ["neighbourhood_cleansed", "neighbourhood"]:
        if col in df.columns:
            return col
    return None


def format_thb(value):
    return f"฿{value:,.0f}"


def plot_config():
    return {
        "displayModeBar": True,
        "modeBarButtonsToRemove": [
            "pan2d", "lasso2d", "select2d"
        ],
        "displaylogo": False,
    }


COLORS = {
    "primary":   "#2563EB",
    "secondary": "#10B981",
    "accent":    "#F59E0B",
    "danger":    "#EF4444",
    "purple":    "#8B5CF6",
    "gray":      "#94A3B8",
}

PLOTLY_TEMPLATE = "plotly_white"


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────

def render_sidebar(df):
    with st.sidebar:
        st.markdown("## 🏠 Bangkok Airbnb")
        st.markdown("### Market Intelligence")
        st.markdown("---")

        # Navigation
        st.markdown("### 📍 Navigation")
        page = st.radio(
            "Select View",
            [
                "📊 Market Overview",
                "💰 Price Analysis",
                "🗺️ Neighbourhood Intel",
                "👤 Host Analysis",
                "⭐ Review Analysis",
                "🗺️ Geographic Map",
                "💹 Revenue Intelligence",
            ],
            label_visibility="collapsed"
        )

        st.markdown("---")
        st.markdown("### 🔧 Filters")

        # Room type filter
        room_types = ["All"] + sorted(
            df["room_type"].dropna().unique().tolist()
        )
        selected_room = st.selectbox("Room Type", room_types)

        # Price range filter
        price_min = int(df["price"].min())
        price_max = int(df["price"].quantile(0.95))
        price_range = st.slider(
            "Price Range (฿/night)",
            min_value=price_min,
            max_value=price_max,
            value=(price_min, price_max),
            step=100,
        )

        # Neighbourhood filter
        ncol = neighbourhood_col(df)
        if ncol:
            neighbourhoods = ["All"] + sorted(
                df[ncol].dropna().unique().tolist()
            )
            selected_neigh = st.selectbox(
                "Neighbourhood", neighbourhoods
            )
        else:
            selected_neigh = "All"

        # Superhost filter
        show_superhost = st.checkbox("Superhost only", value=False)

        st.markdown("---")
        st.markdown("### ℹ️ Dataset Info")
        st.metric("Total Listings", f"{len(df):,}")
        st.metric("Neighbourhoods",
                  f"{df[ncol].nunique():,}" if ncol else "N/A")
        st.metric("Avg Price", format_thb(df["price"].median()))

        st.markdown("---")
        st.markdown(
            "**Assignment:** Expernetic Data Engineer Intern  \n"
            "**Author:** Imasha Ranasinghe  \n"
            "**City:** Bangkok, Thailand"
        )

    return page, selected_room, price_range, selected_neigh, show_superhost


def apply_filters(df, selected_room, price_range,
                  selected_neigh, show_superhost):
    filtered = df.copy()

    if selected_room != "All":
        filtered = filtered[filtered["room_type"] == selected_room]

    filtered = filtered[
        (filtered["price"] >= price_range[0]) &
        (filtered["price"] <= price_range[1])
    ]

    ncol = neighbourhood_col(filtered)
    if selected_neigh != "All" and ncol:
        filtered = filtered[filtered[ncol] == selected_neigh]

    if show_superhost and "host_is_superhost" in filtered.columns:
        filtered = filtered[
            filtered["host_is_superhost"].isin(
                [True, "t", 1, "True"]
            )
        ]

    return filtered


# ─────────────────────────────────────────────
# PAGE 1 — MARKET OVERVIEW
# ─────────────────────────────────────────────

def page_market_overview(df, filtered):
    st.markdown(
        '<div class="section-header">📊 Bangkok Airbnb Market Overview</div>',
        unsafe_allow_html=True
    )

    # ── KPI Row 1 ──
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric(
            "Total Listings",
            f"{len(filtered):,}",
            delta=f"{len(filtered) - len(df):,} from filters"
            if len(filtered) != len(df) else None
        )
    with col2:
        st.metric(
            "Median Price/Night",
            format_thb(filtered["price"].median())
        )
    with col3:
        avg_rating = filtered["review_scores_rating"].mean() \
            if "review_scores_rating" in filtered.columns else None
        st.metric(
            "Avg Rating",
            f"{avg_rating:.2f} ⭐" if avg_rating else "N/A"
        )
    with col4:
        avg_occ = filtered["occupancy_rate"].mean() * 100 \
            if "occupancy_rate" in filtered.columns else None
        st.metric(
            "Avg Occupancy",
            f"{avg_occ:.1f}%" if avg_occ else "N/A"
        )
    with col5:
        total_hosts = filtered["host_id"].nunique() \
            if "host_id" in filtered.columns else 0
        st.metric("Unique Hosts", f"{total_hosts:,}")

    st.markdown("---")

    # ── KPI Row 2 ──
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        avg_rev = filtered["estimated_annual_revenue"].mean() \
            if "estimated_annual_revenue" in filtered.columns else None
        st.metric(
            "Avg Annual Revenue",
            format_thb(avg_rev) if avg_rev else "N/A"
        )
    with col2:
        superhost_pct = 0
        if "host_is_superhost" in filtered.columns:
            superhost_pct = filtered["host_is_superhost"].isin(
                [True, "t", 1, "True"]
            ).mean() * 100
        st.metric("Superhost %", f"{superhost_pct:.1f}%")
    with col3:
        commercial_pct = 0
        if "host_is_commercial" in filtered.columns:
            commercial_pct = filtered["host_is_commercial"].isin(
                [True, 1]
            ).mean() * 100
        st.metric("Commercial Host %", f"{commercial_pct:.1f}%")
    with col4:
        total_reviews = filtered["number_of_reviews"].sum() \
            if "number_of_reviews" in filtered.columns else 0
        st.metric("Total Reviews", f"{total_reviews:,}")

    st.markdown("---")

    # ── Charts Row ──
    col1, col2 = st.columns(2)

    with col1:
        # Room type distribution
        room_dist = filtered["room_type"].value_counts()
        fig = px.pie(
            values=room_dist.values,
            names=room_dist.index,
            title="Listing Mix by Room Type",
            color_discrete_sequence=list(COLORS.values()),
            hole=0.4,
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            height=350,
            legend=dict(orientation="h", y=-0.1)
        )
        st.plotly_chart(fig, use_container_width=True,
                        config=plot_config())

    with col2:
        # Price distribution
        prices_capped = filtered[
            filtered["price"] <= filtered["price"].quantile(0.95)
        ]["price"]
        fig = px.histogram(
            prices_capped,
            nbins=60,
            title="Nightly Price Distribution",
            labels={"value": "Price (฿)", "count": "Listings"},
            color_discrete_sequence=[COLORS["primary"]],
        )
        fig.add_vline(
            x=prices_capped.median(),
            line_dash="dash",
            line_color=COLORS["danger"],
            annotation_text=f"Median: {format_thb(prices_capped.median())}",
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            height=350,
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True,
                        config=plot_config())

    # ── Insight ──
    st.markdown(
        f'<div class="insight-box">💡 <b>Market Insight:</b> '
        f'The Bangkok Airbnb market has {len(filtered):,} active listings '
        f'with a median price of {format_thb(filtered["price"].median())}/night. '
        f'Entire home/apt listings dominate the supply mix. '
        f'{commercial_pct:.1f}% of listings are managed by commercial operators '
        f'with multiple properties.</div>',
        unsafe_allow_html=True
    )


# ─────────────────────────────────────────────
# PAGE 2 — PRICE ANALYSIS
# ─────────────────────────────────────────────

def page_price_analysis(df, filtered):
    st.markdown(
        '<div class="section-header">💰 Price Analysis</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        # Price by room type — box plot
        price_capped = filtered[
            filtered["price"] <= filtered["price"].quantile(0.95)
        ]
        fig = px.box(
            price_capped,
            x="room_type", y="price",
            title="Price Distribution by Room Type",
            color="room_type",
            color_discrete_sequence=list(COLORS.values()),
            labels={"price": "Price (฿)", "room_type": "Room Type"},
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            height=400, showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True,
                        config=plot_config())

    with col2:
        # Price vs accommodates scatter
        sample = filtered[
            filtered["price"] <= filtered["price"].quantile(0.95)
        ].sample(min(2000, len(filtered)), random_state=42)

        fig = px.scatter(
            sample,
            x="accommodates", y="price",
            color="room_type",
            title="Price vs Capacity",
            labels={
                "accommodates": "Max Guests",
                "price": "Price (฿)"
            },
            color_discrete_sequence=list(COLORS.values()),
            opacity=0.5,
            trendline="lowess",
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            height=400
        )
        st.plotly_chart(fig, use_container_width=True,
                        config=plot_config())

    # ── Neighbourhood price ranking ──
    ncol = neighbourhood_col(filtered)
    if ncol:
        st.markdown("#### 🏘️ Neighbourhood Price Ranking")

        neigh_price = (
            filtered.groupby(ncol)
            .agg(
                median_price=("price", "median"),
                avg_price=("price", "mean"),
                listing_count=("id", "count"),
            )
            .reset_index()
            .sort_values("median_price", ascending=False)
            .head(20)
        )

        fig = px.bar(
            neigh_price,
            x=ncol, y="median_price",
            title="Top 20 Neighbourhoods by Median Price",
            color="median_price",
            color_continuous_scale="Blues",
            labels={
                ncol: "Neighbourhood",
                "median_price": "Median Price (฿)"
            },
            text="median_price",
        )
        fig.update_traces(
            texttemplate="฿%{text:,.0f}",
            textposition="outside"
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            height=450,
            xaxis_tickangle=-45,
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig, use_container_width=True,
                        config=plot_config())

    # ── Weekend premium ──
    if "weekend_price_premium_pct" in filtered.columns:
        st.markdown("#### 📅 Weekend Price Premium")
        col1, col2 = st.columns(2)

        with col1:
            premiums = filtered["weekend_price_premium_pct"].dropna()
            premiums = premiums[premiums.between(-100, 200)]
            fig = px.histogram(
                premiums,
                nbins=50,
                title="Weekend Price Premium Distribution",
                labels={
                    "value": "Weekend Premium (%)",
                    "count": "Listings"
                },
                color_discrete_sequence=[COLORS["accent"]],
            )
            fig.add_vline(
                x=0, line_dash="dash",
                line_color=COLORS["danger"],
                annotation_text="No premium"
            )
            fig.add_vline(
                x=premiums.median(),
                line_dash="dot",
                line_color=COLORS["primary"],
                annotation_text=f"Median: {premiums.median():.1f}%"
            )
            fig.update_layout(
                template=PLOTLY_TEMPLATE,
                height=350, showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True,
                            config=plot_config())

        with col2:
            if "avg_price_weekend" in filtered.columns \
                    and "avg_price_weekday" in filtered.columns:
                weekend_by_room = (
                    filtered.groupby("room_type")
                    .agg(
                        avg_weekend=("avg_price_weekend", "mean"),
                        avg_weekday=("avg_price_weekday", "mean"),
                    )
                    .reset_index()
                    .dropna()
                )
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    name="Weekend",
                    x=weekend_by_room["room_type"],
                    y=weekend_by_room["avg_weekend"],
                    marker_color=COLORS["accent"]
                ))
                fig.add_trace(go.Bar(
                    name="Weekday",
                    x=weekend_by_room["room_type"],
                    y=weekend_by_room["avg_weekday"],
                    marker_color=COLORS["primary"]
                ))
                fig.update_layout(
                    barmode="group",
                    title="Weekend vs Weekday Avg Price by Room Type",
                    template=PLOTLY_TEMPLATE,
                    height=350,
                    yaxis_title="Avg Price (฿)",
                )
                st.plotly_chart(fig, use_container_width=True,
                                config=plot_config())


# ─────────────────────────────────────────────
# PAGE 3 — NEIGHBOURHOOD INTELLIGENCE
# ─────────────────────────────────────────────

def page_neighbourhood(df, filtered):
    st.markdown(
        '<div class="section-header">🗺️ Neighbourhood Intelligence</div>',
        unsafe_allow_html=True
    )

    ncol = neighbourhood_col(filtered)
    if not ncol:
        st.warning("Neighbourhood data not available.")
        return

    # Build neighbourhood scorecard
    neigh_stats = (
        filtered.groupby(ncol)
        .agg(
            listing_count=("id", "count"),
            median_price=("price", "median"),
            avg_rating=("review_scores_rating", "mean"),
            avg_occupancy=("occupancy_rate", "mean"),
            avg_revenue=("estimated_annual_revenue", "mean"),
            pct_entire_home=(
                "room_type",
                lambda x: (x == "Entire Home/Apt").mean() * 100
            ),
        )
        .reset_index()
        .dropna(subset=["median_price"])
    )
    neigh_stats["avg_occupancy_pct"] = (
        neigh_stats["avg_occupancy"] * 100
    ).round(1)

    # ── Scorecard table ──
    st.markdown("#### 📋 Full Neighbourhood Scorecard")

    display_cols = {
        ncol: "Neighbourhood",
        "listing_count": "Listings",
        "median_price": "Median Price (฿)",
        "avg_rating": "Avg Rating",
        "avg_occupancy_pct": "Avg Occupancy %",
        "avg_revenue": "Avg Annual Revenue (฿)",
        "pct_entire_home": "% Entire Home",
    }
    display_df = neigh_stats[list(display_cols.keys())].rename(
        columns=display_cols
    ).sort_values("Listings", ascending=False)

    # Format
    display_df["Median Price (฿)"] = display_df[
        "Median Price (฿)"
    ].apply(lambda x: f"฿{x:,.0f}")
    display_df["Avg Annual Revenue (฿)"] = display_df[
        "Avg Annual Revenue (฿)"
    ].apply(
        lambda x: f"฿{x:,.0f}" if pd.notna(x) else "N/A"
    )
    display_df["Avg Rating"] = display_df["Avg Rating"].apply(
        lambda x: f"{x:.2f}" if pd.notna(x) else "N/A"
    )
    display_df["% Entire Home"] = display_df[
        "% Entire Home"
    ].apply(lambda x: f"{x:.1f}%")
    display_df["Avg Occupancy %"] = display_df[
        "Avg Occupancy %"
    ].apply(lambda x: f"{x:.1f}%")

    st.dataframe(
        display_df,
        use_container_width=True,
        height=350
    )

    # ── Bubble chart ──
    st.markdown("#### 🫧 Neighbourhood Comparison Bubble Chart")
    st.caption(
        "Bubble size = number of listings | "
        "X = median price | Y = avg occupancy"
    )

    fig = px.scatter(
        neigh_stats.dropna(
            subset=["median_price", "avg_occupancy_pct",
                    "avg_rating"]
        ),
        x="median_price",
        y="avg_occupancy_pct",
        size="listing_count",
        color="avg_rating",
        hover_name=ncol,
        title="Neighbourhood: Price vs Occupancy vs Rating",
        labels={
            "median_price": "Median Price (฿)",
            "avg_occupancy_pct": "Avg Occupancy (%)",
            "avg_rating": "Avg Rating",
            "listing_count": "Listings",
        },
        color_continuous_scale="RdYlGn",
        size_max=50,
        template=PLOTLY_TEMPLATE,
    )
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True,
                    config=plot_config())

    # ── Investment opportunity score ──
    st.markdown("#### 💡 Investment Opportunity Score")
    st.caption(
        "Score = 40% × occupancy + 40% × revenue potential + 20% × rating"
    )

    neigh_stats["opportunity_score"] = (
        (neigh_stats["avg_occupancy_pct"].fillna(0) / 100 * 40) +
        (neigh_stats["avg_revenue"].fillna(0) /
         neigh_stats["avg_revenue"].max() * 40) +
        (neigh_stats["avg_rating"].fillna(0) / 5.0 * 20)
    ).round(2)

    top_opps = neigh_stats.nlargest(15, "opportunity_score")

    fig = px.bar(
        top_opps,
        x="opportunity_score",
        y=ncol,
        orientation="h",
        title="Top 15 Neighbourhoods by Investment Opportunity Score",
        color="opportunity_score",
        color_continuous_scale="Blues",
        labels={
            "opportunity_score": "Opportunity Score",
            ncol: "Neighbourhood",
        },
        text="opportunity_score",
    )
    fig.update_traces(
        texttemplate="%{text:.1f}",
        textposition="outside"
    )
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        height=500,
        yaxis=dict(autorange="reversed"),
        coloraxis_showscale=False,
    )
    st.plotly_chart(fig, use_container_width=True,
                    config=plot_config())


# ─────────────────────────────────────────────
# PAGE 4 — HOST ANALYSIS
# ─────────────────────────────────────────────

def page_host_analysis(df, filtered):
    st.markdown(
        '<div class="section-header">👤 Host & Supply Analysis</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        # Commercial vs casual
        if "host_is_commercial" in filtered.columns:
            host_type = filtered["host_is_commercial"].map(
                {True: "Commercial (>1 listing)",
                 False: "Casual (1 listing)",
                 1: "Commercial (>1 listing)",
                 0: "Casual (1 listing)"}
            ).value_counts()

            fig = px.pie(
                values=host_type.values,
                names=host_type.index,
                title="Commercial vs Casual Hosts",
                color_discrete_sequence=[
                    COLORS["primary"], COLORS["secondary"]
                ],
                hole=0.4,
            )
            fig.update_layout(
                template=PLOTLY_TEMPLATE, height=350
            )
            st.plotly_chart(fig, use_container_width=True,
                            config=plot_config())

    with col2:
        # Superhost distribution
        if "host_is_superhost" in filtered.columns:
            sh = filtered["host_is_superhost"].map(
                {True: "Superhost", False: "Regular",
                 "t": "Superhost", "f": "Regular",
                 1: "Superhost", 0: "Regular"}
            ).value_counts()

            fig = px.pie(
                values=sh.values,
                names=sh.index,
                title="Superhost vs Regular Host",
                color_discrete_sequence=[
                    COLORS["accent"], COLORS["gray"]
                ],
                hole=0.4,
            )
            fig.update_layout(
                template=PLOTLY_TEMPLATE, height=350
            )
            st.plotly_chart(fig, use_container_width=True,
                            config=plot_config())

    # ── Superhost performance comparison ──
    if "host_is_superhost" in filtered.columns:
        st.markdown("#### 🏆 Superhost vs Regular: Performance")

        filtered["host_label"] = filtered[
            "host_is_superhost"
        ].map(
            {True: "Superhost", False: "Regular",
             "t": "Superhost", "f": "Regular",
             1: "Superhost", 0: "Regular"}
        )

        metrics = {
            "price": "Median Price (฿)",
            "review_scores_rating": "Avg Rating",
            "occupancy_rate": "Avg Occupancy",
            "estimated_annual_revenue": "Avg Annual Revenue (฿)",
        }

        available_metrics = {
            k: v for k, v in metrics.items()
            if k in filtered.columns
        }

        perf = (
            filtered
            .groupby("host_label")[list(available_metrics.keys())]
            .mean()
            .reset_index()
        )

        cols = st.columns(len(available_metrics))
        for col, (metric, label) in zip(
            cols, available_metrics.items()
        ):
            with col:
                vals = perf.set_index("host_label")[metric]
                super_val = vals.get("Superhost", 0)
                regular_val = vals.get("Regular", 0)
                delta = (
                    (super_val - regular_val) / regular_val * 100
                    if regular_val else 0
                )

                if metric in ["price", "estimated_annual_revenue"]:
                    display = format_thb(super_val)
                elif metric == "occupancy_rate":
                    display = f"{super_val * 100:.1f}%"
                else:
                    display = f"{super_val:.3f}"

                st.metric(
                    f"Superhost {label}",
                    display,
                    delta=f"{delta:+.1f}% vs Regular"
                )

    # ── Host tenure analysis ──
    if "host_tenure_years" in filtered.columns:
        st.markdown("#### 📅 Host Tenure Distribution")

        tenure = filtered["host_tenure_years"].dropna()
        tenure = tenure[tenure.between(0, 15)]

        fig = px.histogram(
            tenure,
            nbins=30,
            title="Distribution of Host Tenure (Years)",
            labels={
                "value": "Years on Platform",
                "count": "Number of Hosts"
            },
            color_discrete_sequence=[COLORS["purple"]],
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            height=350, showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True,
                        config=plot_config())

    # ── Portfolio size ──
    if "calculated_host_listings_count" in filtered.columns:
        st.markdown("#### 📦 Host Portfolio Size Distribution")

        portfolio = filtered[
            "calculated_host_listings_count"
        ].dropna()

        bins   = [1, 2, 3, 6, 11, 51, portfolio.max() + 1]
        labels = ["1", "2", "3–5", "6–10", "11–50", "50+"]
        binned = pd.cut(
            portfolio, bins=bins, labels=labels, right=False
        ).value_counts().sort_index()

        fig = px.bar(
            x=binned.index.astype(str),
            y=binned.values,
            title="Host Portfolio Size (Listings per Host)",
            labels={
                "x": "Listings per Host",
                "y": "Number of Listings"
            },
            color=binned.values,
            color_continuous_scale="Blues",
            text=binned.values,
        )
        fig.update_traces(
            texttemplate="%{text:,}",
            textposition="outside"
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            height=350,
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig, use_container_width=True,
                        config=plot_config())


# ─────────────────────────────────────────────
# PAGE 5 — REVIEW ANALYSIS
# ─────────────────────────────────────────────

def page_review_analysis(df, filtered, reviews):
    st.markdown(
        '<div class="section-header">⭐ Review & Demand Analysis</div>',
        unsafe_allow_html=True
    )

    # ── Review score distributions ──
    col1, col2 = st.columns(2)

    with col1:
        if "review_scores_rating" in filtered.columns:
            ratings = filtered["review_scores_rating"].dropna()
            fig = px.histogram(
                ratings,
                nbins=40,
                title="Overall Rating Distribution",
                labels={
                    "value": "Rating Score",
                    "count": "Listings"
                },
                color_discrete_sequence=[COLORS["secondary"]],
            )
            fig.add_vline(
                x=ratings.median(),
                line_dash="dash",
                line_color=COLORS["danger"],
                annotation_text=f"Median: {ratings.median():.2f}"
            )
            fig.update_layout(
                template=PLOTLY_TEMPLATE,
                height=350, showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True,
                            config=plot_config())

    with col2:
        # Sub-dimension radar
        sub_dims = [
            "review_scores_cleanliness",
            "review_scores_location",
            "review_scores_communication",
            "review_scores_checkin",
            "review_scores_accuracy",
            "review_scores_value",
        ]
        available = [c for c in sub_dims if c in filtered.columns]
        if available:
            means = filtered[available].mean()
            labels = [
                c.replace("review_scores_", "").title()
                for c in available
            ]

            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=means.values.tolist() + [means.values[0]],
                theta=labels + [labels[0]],
                fill="toself",
                fillcolor=f"rgba(37, 99, 235, 0.2)",
                line=dict(color=COLORS["primary"], width=2),
                name="Avg Score"
            ))
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[4.0, 5.0]
                    )
                ),
                title="Review Sub-Dimension Radar",
                template=PLOTLY_TEMPLATE,
                height=350,
                showlegend=False,
            )
            st.plotly_chart(fig, use_container_width=True,
                            config=plot_config())

    # ── Review volume trend ──
    if not reviews.empty and "date" in reviews.columns:
        st.markdown("#### 📈 Review Volume Trend (Demand Proxy)")

        monthly = (
            reviews
            .dropna(subset=["date"])
            .groupby(reviews["date"].dt.to_period("M"))
            .size()
            .reset_index()
        )
        monthly.columns = ["period", "count"]
        monthly["date"] = monthly["period"].dt.to_timestamp()
        monthly = monthly[monthly["date"] >= "2018-01-01"]

        fig = px.area(
            monthly,
            x="date", y="count",
            title="Monthly Review Volume (Booking Demand Proxy)",
            labels={
                "date": "Month",
                "count": "Number of Reviews"
            },
            color_discrete_sequence=[COLORS["primary"]],
        )
        fig.add_vrect(
            x0="2020-03-01", x1="2021-06-01",
            fillcolor=COLORS["danger"],
            opacity=0.1,
            annotation_text="COVID-19",
            annotation_position="top left",
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            height=400,
        )
        st.plotly_chart(fig, use_container_width=True,
                        config=plot_config())

    # ── Review count vs rating ──
    st.markdown("#### 🔍 Review Count vs Rating")

    if "number_of_reviews" in filtered.columns \
            and "review_scores_rating" in filtered.columns:
        sample = filtered[
            filtered["price"] <= filtered["price"].quantile(0.95)
        ].sample(
            min(3000, len(filtered)), random_state=42
        ).dropna(subset=["review_scores_rating"])

        fig = px.scatter(
            sample,
            x="number_of_reviews",
            y="review_scores_rating",
            color="room_type",
            size="price",
            title="Review Count vs Rating (size=price)",
            labels={
                "number_of_reviews": "Number of Reviews",
                "review_scores_rating": "Rating Score",
                "room_type": "Room Type",
            },
            color_discrete_sequence=list(COLORS.values()),
            opacity=0.5,
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE, height=400
        )
        st.plotly_chart(fig, use_container_width=True,
                        config=plot_config())


# ─────────────────────────────────────────────
# PAGE 6 — GEOGRAPHIC MAP
# ─────────────────────────────────────────────

def page_geographic_map(df, filtered):
    st.markdown(
        '<div class="section-header">🗺️ Geographic Distribution</div>',
        unsafe_allow_html=True
    )

    if "latitude" not in filtered.columns \
            or "longitude" not in filtered.columns:
        st.warning("Location data not available.")
        return

    # Controls
    col1, col2, col3 = st.columns(3)
    with col1:
        color_by = st.selectbox(
            "Color listings by",
            ["price", "review_scores_rating",
             "occupancy_rate", "room_type"]
        )
    with col2:
        max_points = st.slider(
            "Max points on map",
            500, 5000, 2000, 500
        )
    with col3:
        map_style = st.selectbox(
            "Map style",
            ["open-street-map", "carto-positron",
             "carto-darkmatter"]
        )

    # Sample and filter valid coordinates
    map_df = filtered[
        filtered["geo_valid"] == True
        if "geo_valid" in filtered.columns
        else filtered["latitude"].notna()
    ].copy()

    map_df = map_df.dropna(subset=["latitude", "longitude"])
    map_df = map_df[
        map_df["latitude"].between(13.0, 14.5) &
        map_df["longitude"].between(100.0, 101.5)
    ]

    if len(map_df) > max_points:
        map_df = map_df.sample(max_points, random_state=42)

    # Cap price for color scale
    if color_by == "price":
        map_df = map_df[
            map_df["price"] <= map_df["price"].quantile(0.95)
        ]

    if map_df.empty:
        st.warning("No valid map data available.")
        return

    # Build hover text
    ncol = neighbourhood_col(map_df)
    map_df["hover_text"] = (
        "Price: ฿" + map_df["price"].apply(
            lambda x: f"{x:,.0f}"
        ) +
        "<br>Room: " + map_df["room_type"].fillna("N/A") +
        (("<br>Area: " + map_df[ncol].fillna("N/A"))
         if ncol else "")
    )

    # Color scale
    if color_by == "room_type":
        fig = px.scatter_mapbox(
            map_df,
            lat="latitude", lon="longitude",
            color="room_type",
            hover_data=["price", "room_type"],
            title=f"Listings by {color_by.replace('_', ' ').title()}",
            zoom=11,
            center={"lat": 13.75, "lon": 100.5},
            mapbox_style=map_style,
            color_discrete_sequence=list(COLORS.values()),
            opacity=0.7,
            size_max=8,
        )
    else:
        fig = px.scatter_mapbox(
            map_df,
            lat="latitude", lon="longitude",
            color=color_by,
            hover_data=["price", "room_type"],
            title=f"Listings by {color_by.replace('_', ' ').title()}",
            zoom=11,
            center={"lat": 13.75, "lon": 100.5},
            mapbox_style=map_style,
            color_continuous_scale="YlOrRd",
            opacity=0.7,
        )

    fig.update_layout(
        height=600,
        margin={"r": 0, "t": 40, "l": 0, "b": 0},
    )
    st.plotly_chart(fig, use_container_width=True,
                    config=plot_config())

    # Map stats
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Listings Shown", f"{len(map_df):,}")
    with col2:
        st.metric("Median Price",
                  format_thb(map_df["price"].median()))
    with col3:
        if ncol:
            st.metric(
                "Neighbourhoods",
                f"{map_df[ncol].nunique():,}"
            )


# ─────────────────────────────────────────────
# PAGE 7 — REVENUE INTELLIGENCE
# ─────────────────────────────────────────────

def page_revenue_intelligence(df, filtered):
    st.markdown(
        '<div class="section-header">💹 Revenue Intelligence</div>',
        unsafe_allow_html=True
    )

    if "estimated_annual_revenue" not in filtered.columns:
        st.warning("Revenue data not available.")
        return

    rev_df = filtered.dropna(
        subset=["estimated_annual_revenue"]
    )
    rev_df = rev_df[rev_df["estimated_annual_revenue"] > 0]

    # ── KPIs ──
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            "Median Annual Revenue",
            format_thb(rev_df["estimated_annual_revenue"].median())
        )
    with col2:
        st.metric(
            "Avg Annual Revenue",
            format_thb(rev_df["estimated_annual_revenue"].mean())
        )
    with col3:
        st.metric(
            "Top 10% Revenue",
            format_thb(
                rev_df["estimated_annual_revenue"].quantile(0.90)
            )
        )
    with col4:
        avg_occ = rev_df["occupancy_rate"].mean() * 100 \
            if "occupancy_rate" in rev_df.columns else 0
        st.metric("Avg Occupancy", f"{avg_occ:.1f}%")

    # ── Revenue by room type ──
    col1, col2 = st.columns(2)

    with col1:
        rev_by_room = (
            rev_df.groupby("room_type")
            ["estimated_annual_revenue"]
            .agg(["mean", "median"])
            .reset_index()
        )
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name="Mean Revenue",
            x=rev_by_room["room_type"],
            y=rev_by_room["mean"],
            marker_color=COLORS["primary"]
        ))
        fig.add_trace(go.Bar(
            name="Median Revenue",
            x=rev_by_room["room_type"],
            y=rev_by_room["median"],
            marker_color=COLORS["secondary"]
        ))
        fig.update_layout(
            barmode="group",
            title="Est. Annual Revenue by Room Type",
            template=PLOTLY_TEMPLATE,
            height=380,
            yaxis_title="Revenue (฿)",
        )
        st.plotly_chart(fig, use_container_width=True,
                        config=plot_config())

    with col2:
        # Revenue distribution
        rev_capped = rev_df[
            rev_df["estimated_annual_revenue"] <=
            rev_df["estimated_annual_revenue"].quantile(0.95)
        ]["estimated_annual_revenue"]

        fig = px.histogram(
            rev_capped,
            nbins=50,
            title="Annual Revenue Distribution",
            labels={
                "value": "Annual Revenue (฿)",
                "count": "Listings"
            },
            color_discrete_sequence=[COLORS["secondary"]],
        )
        fig.add_vline(
            x=rev_capped.median(),
            line_dash="dash",
            line_color=COLORS["danger"],
            annotation_text=f"Median: {format_thb(rev_capped.median())}"
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            height=380, showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True,
                        config=plot_config())

    # ── Revenue by neighbourhood ──
    ncol = neighbourhood_col(rev_df)
    if ncol:
        st.markdown("#### 🏘️ Revenue by Neighbourhood (Top 15)")

        rev_neigh = (
            rev_df.groupby(ncol)
            ["estimated_annual_revenue"]
            .agg(["mean", "median", "count"])
            .reset_index()
            .rename(columns={
                "mean": "avg_revenue",
                "median": "median_revenue",
                "count": "listings"
            })
            .query("listings >= 5")
            .sort_values("avg_revenue", ascending=False)
            .head(15)
        )

        fig = px.bar(
            rev_neigh,
            x=ncol, y="avg_revenue",
            title="Avg Annual Revenue by Neighbourhood (Top 15)",
            color="avg_revenue",
            color_continuous_scale="Greens",
            text="avg_revenue",
            labels={
                ncol: "Neighbourhood",
                "avg_revenue": "Avg Annual Revenue (฿)"
            },
        )
        fig.update_traces(
            texttemplate="฿%{text:,.0f}",
            textposition="outside"
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            height=450,
            xaxis_tickangle=-45,
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig, use_container_width=True,
                        config=plot_config())

    # ── Price vs Occupancy scatter ──
    st.markdown("#### 💡 Price vs Occupancy (Revenue Sweet Spot)")

    if "occupancy_rate" in rev_df.columns:
        sample = rev_df.sample(
            min(3000, len(rev_df)), random_state=42
        )
        fig = px.scatter(
            sample,
            x="price",
            y="occupancy_rate",
            color="estimated_annual_revenue",
            size="estimated_annual_revenue",
            title="Price vs Occupancy Rate (color & size = revenue)",
            labels={
                "price": "Nightly Price (฿)",
                "occupancy_rate": "Occupancy Rate",
                "estimated_annual_revenue": "Annual Revenue (฿)",
            },
            color_continuous_scale="Viridis",
            opacity=0.6,
            size_max=20,
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            height=450,
        )
        st.plotly_chart(fig, use_container_width=True,
                        config=plot_config())

        st.markdown(
            '<div class="insight-box">💡 <b>Revenue Sweet Spot:</b> '
            "The highest-revenue listings are not always the most expensive. "
            "Listings with moderate pricing and high occupancy often "
            "outperform luxury listings with low occupancy. "
            "This suggests optimal pricing is below the market cap, "
            "not at it.</div>",
            unsafe_allow_html=True
        )


# ─────────────────────────────────────────────
# MAIN APP
# ─────────────────────────────────────────────

def main():
    # Load data
    df      = load_master()
    reviews = load_reviews()

    # Sidebar & filters
    page, selected_room, price_range, \
        selected_neigh, show_superhost = render_sidebar(df)

    # Apply filters
    filtered = apply_filters(
        df, selected_room, price_range,
        selected_neigh, show_superhost
    )

    # Header
    st.markdown(
        "# 🏠 Bangkok Airbnb Market Intelligence Dashboard"
    )
    st.markdown(
        f"**{len(filtered):,} listings** · "
        f"Filtered from {len(df):,} total · "
        f"City: Bangkok, Thailand · "
        f"Expernetic Data Engineer Intern Assessment"
    )
    st.markdown("---")

    # Route to page
    if page == "📊 Market Overview":
        page_market_overview(df, filtered)
    elif page == "💰 Price Analysis":
        page_price_analysis(df, filtered)
    elif page == "🗺️ Neighbourhood Intel":
        page_neighbourhood(df, filtered)
    elif page == "👤 Host Analysis":
        page_host_analysis(df, filtered)
    elif page == "⭐ Review Analysis":
        page_review_analysis(df, filtered, reviews)
    elif page == "🗺️ Geographic Map":
        page_geographic_map(df, filtered)
    elif page == "💹 Revenue Intelligence":
        page_revenue_intelligence(df, filtered)


if __name__ == "__main__":
    main()