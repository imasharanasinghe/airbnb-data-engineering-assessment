"""
theme.py
--------
Design System — BuildCraft-Inspired Glassmorphism Theme
Dark navy sidebar · Orange accent · Moderate glass effect

Author: Imasha Ranasinghe
Assignment: Expernetic Data Engineer Intern
"""

import streamlit as st

# ─────────────────────────────────────────────
# COLOR PALETTE
# ─────────────────────────────────────────────

COLORS = {
    "navy_900":    "#0F1729",
    "navy_800":    "#16213E",
    "navy_700":    "#1E2A4A",
    "navy_600":    "#2A3B5C",
    "orange_500":  "#F97316",
    "orange_400":  "#FB923C",
    "orange_100":  "#FFEDD5",
    "white":       "#FFFFFF",
    "off_white":   "#F8FAFC",
    "slate_50":    "#F1F5F9",
    "slate_200":   "#E2E8F0",
    "slate_400":   "#94A3B8",
    "slate_500":   "#64748B",
    "slate_700":   "#334155",
    "success":     "#10B981",
    "danger":      "#EF4444",
    "info":        "#3B82F6",
}

# Chart palette in brand order
CHART_PALETTE = [
    COLORS["orange_500"], COLORS["navy_700"], COLORS["info"],
    COLORS["success"], COLORS["orange_400"], COLORS["slate_400"],
    COLORS["danger"], COLORS["navy_600"],
]

PLOTLY_TEMPLATE = "plotly_white"


# ─────────────────────────────────────────────
# GLOBAL CSS INJECTION
# ─────────────────────────────────────────────

def inject_global_css():
    st.markdown(f"""
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
    }}

    /* ── App background ── */
    .stApp {{
        background: linear-gradient(160deg, #F8FAFC 0%, #EEF2FF 45%, #FFF7ED 100%);
        background-attachment: fixed;
    }}

    /* ── Hide default Streamlit chrome ── */
    #MainMenu {{ visibility: hidden; }}
    footer {{ visibility: hidden; }}
    header[data-testid="stHeader"] {{ background: transparent; }}

    /* ── Sidebar — dark navy ── */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {COLORS['navy_900']} 0%, {COLORS['navy_800']} 100%);
        border-right: 1px solid rgba(255,255,255,0.06);
    }}
    section[data-testid="stSidebar"] * {{
        color: {COLORS['slate_200']} !important;
    }}
    section[data-testid="stSidebar"] hr {{
        border-color: rgba(255,255,255,0.08);
    }}

    /* Sidebar radio buttons styled as nav items */
    section[data-testid="stSidebar"] div[role="radiogroup"] label {{
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 10px;
        padding: 10px 14px !important;
        margin-bottom: 6px;
        transition: all 0.2s ease;
        width: 100%;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
        background: rgba(249, 115, 22, 0.12);
        border-color: rgba(249, 115, 22, 0.35);
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] {{
        background: linear-gradient(135deg, {COLORS['orange_500']}, {COLORS['orange_400']});
        border-color: {COLORS['orange_500']};
    }}

    /* Sidebar metric styling */
    section[data-testid="stSidebar"] div[data-testid="metric-container"] {{
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 10px;
        padding: 10px 14px;
    }}

    /* ── Glass card base class ── */
    .glass-card {{
        background: rgba(255, 255, 255, 0.55);
        backdrop-filter: blur(16px) saturate(180%);
        -webkit-backdrop-filter: blur(16px) saturate(180%);
        border: 1px solid rgba(255, 255, 255, 0.6);
        border-radius: 18px;
        padding: 22px 24px;
        box-shadow:
            0 8px 32px rgba(15, 23, 41, 0.08),
            inset 0 1px 0 rgba(255,255,255,0.6);
        margin-bottom: 18px;
    }}

    .glass-card-dark {{
        background: linear-gradient(135deg, rgba(15,23,41,0.92), rgba(30,42,74,0.92));
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 18px;
        padding: 22px 24px;
        box-shadow: 0 8px 32px rgba(15, 23, 41, 0.25);
        margin-bottom: 18px;
    }}

    /* ── Hero banner ── */
    .hero-banner {{
        background: linear-gradient(120deg, {COLORS['navy_900']} 0%, {COLORS['navy_700']} 60%, #2D3A5C 100%);
        border-radius: 22px;
        padding: 38px 40px;
        margin-bottom: 26px;
        position: relative;
        overflow: hidden;
        box-shadow: 0 12px 40px rgba(15,23,41,0.25);
    }}
    .hero-banner::before {{
        content: '';
        position: absolute;
        top: -50%; right: -10%;
        width: 400px; height: 400px;
        background: radial-gradient(circle, rgba(249,115,22,0.25) 0%, transparent 70%);
        border-radius: 50%;
    }}
    .hero-title {{
        color: white;
        font-size: 30px;
        font-weight: 800;
        margin: 0 0 6px 0;
        position: relative;
        z-index: 1;
    }}
    .hero-title .accent {{
        color: {COLORS['orange_400']};
    }}
    .hero-subtitle {{
        color: {COLORS['slate_400']};
        font-size: 14.5px;
        margin: 0;
        position: relative;
        z-index: 1;
    }}
    .hero-badge {{
        display: inline-block;
        background: rgba(249,115,22,0.15);
        border: 1px solid rgba(249,115,22,0.4);
        color: {COLORS['orange_400']};
        font-size: 11.5px;
        font-weight: 700;
        letter-spacing: 0.6px;
        text-transform: uppercase;
        padding: 5px 14px;
        border-radius: 20px;
        margin-bottom: 14px;
        position: relative;
        z-index: 1;
    }}

    /* ── Section header pill ── */
    .section-eyebrow {{
        color: {COLORS['orange_500']};
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 4px;
    }}
    .section-title {{
        color: {COLORS['navy_900']};
        font-size: 22px;
        font-weight: 800;
        margin: 0 0 18px 0;
    }}

    /* ── KPI Cards ── */
    .kpi-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
        gap: 16px;
        margin-bottom: 24px;
    }}
    .kpi-card {{
        background: rgba(255,255,255,0.6);
        backdrop-filter: blur(14px) saturate(180%);
        -webkit-backdrop-filter: blur(14px) saturate(180%);
        border: 1px solid rgba(255,255,255,0.7);
        border-radius: 16px;
        padding: 20px;
        position: relative;
        overflow: hidden;
        box-shadow: 0 6px 20px rgba(15,23,41,0.06);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }}
    .kpi-card:hover {{
        transform: translateY(-3px);
        box-shadow: 0 12px 28px rgba(15,23,41,0.12);
    }}
    .kpi-icon {{
        width: 42px; height: 42px;
        border-radius: 12px;
        display: flex; align-items: center; justify-content: center;
        font-size: 20px;
        margin-bottom: 14px;
    }}
    .kpi-icon.orange {{ background: linear-gradient(135deg, #FED7AA, #FDBA74); }}
    .kpi-icon.navy   {{ background: linear-gradient(135deg, #CBD5E1, #94A3B8); }}
    .kpi-icon.green  {{ background: linear-gradient(135deg, #A7F3D0, #6EE7B7); }}
    .kpi-icon.blue   {{ background: linear-gradient(135deg, #BFDBFE, #93C5FD); }}

    .kpi-value {{
        color: {COLORS['navy_900']};
        font-size: 26px;
        font-weight: 800;
        line-height: 1.1;
        margin-bottom: 2px;
    }}
    .kpi-label {{
        color: {COLORS['slate_500']};
        font-size: 12.5px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }}
    .kpi-delta {{
        display: inline-flex;
        align-items: center;
        gap: 4px;
        font-size: 12px;
        font-weight: 700;
        margin-top: 10px;
        padding: 3px 9px;
        border-radius: 20px;
    }}
    .kpi-delta.up   {{ background: #DCFCE7; color: #15803D; }}
    .kpi-delta.down {{ background: #FEE2E2; color: #B91C1C; }}
    .kpi-delta.flat {{ background: #F1F5F9; color: #64748B; }}

    /* ── Badge / Pill tags ── */
    .badge {{
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 11.5px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.3px;
    }}
    .badge-orange {{ background: {COLORS['orange_500']}; color: white; }}
    .badge-navy   {{ background: {COLORS['navy_800']}; color: white; }}
    .badge-soft   {{ background: {COLORS['orange_100']}; color: {COLORS['orange_500']}; }}

    /* ── Chart container card ── */
    .chart-card {{
        background: rgba(255,255,255,0.65);
        backdrop-filter: blur(14px) saturate(180%);
        -webkit-backdrop-filter: blur(14px) saturate(180%);
        border: 1px solid rgba(255,255,255,0.7);
        border-radius: 18px;
        padding: 18px 20px 6px 20px;
        box-shadow: 0 6px 24px rgba(15,23,41,0.07);
        margin-bottom: 20px;
    }}
    .chart-card-title {{
        color: {COLORS['navy_900']};
        font-size: 15px;
        font-weight: 700;
        margin-bottom: 2px;
    }}
    .chart-card-subtitle {{
        color: {COLORS['slate_500']};
        font-size: 12.5px;
        margin-bottom: 10px;
    }}

    /* ── Insight box (BuildCraft-style icon checklist) ── */
    .insight-row {{
        display: flex;
        align-items: flex-start;
        gap: 12px;
        background: rgba(255,255,255,0.55);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.7);
        border-left: 4px solid {COLORS['orange_500']};
        border-radius: 0 14px 14px 0;
        padding: 14px 18px;
        margin: 10px 0;
        font-size: 13.5px;
        color: {COLORS['navy_900']};
        line-height: 1.55;
    }}
    .insight-icon {{
        font-size: 18px;
        flex-shrink: 0;
        margin-top: 1px;
    }}

    /* ── Streamlit native overrides ── */
    div[data-testid="stMetric"] {{
        background: rgba(255,255,255,0.6);
        backdrop-filter: blur(14px);
        border: 1px solid rgba(255,255,255,0.7);
        border-radius: 16px;
        padding: 16px 18px;
        box-shadow: 0 6px 20px rgba(15,23,41,0.06);
    }}
    div[data-testid="stMetric"] label {{
        color: {COLORS['slate_500']} !important;
        font-weight: 600 !important;
        font-size: 12px !important;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }}
    div[data-testid="stMetricValue"] {{
        color: {COLORS['navy_900']} !important;
        font-weight: 800 !important;
    }}

    /* DataFrames */
    div[data-testid="stDataFrame"] {{
        border-radius: 14px;
        overflow: hidden;
        border: 1px solid {COLORS['slate_200']};
    }}

    /* Buttons */
    .stButton button {{
        background: linear-gradient(135deg, {COLORS['orange_500']}, {COLORS['orange_400']});
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 700;
        padding: 8px 20px;
        box-shadow: 0 4px 14px rgba(249,115,22,0.3);
    }}

    /* Selectbox / sliders in main area */
    div[data-baseweb="select"] {{
        border-radius: 10px !important;
    }}

    /* Tabs */
    button[data-baseweb="tab"] {{
        font-weight: 600;
        color: {COLORS['slate_500']};
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: {COLORS['orange_500']};
    }}

    /* Sidebar selectbox styling */
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
        background: rgba(255,255,255,0.06) !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
        border-radius: 10px !important;
        color: white !important;
    }}
    section[data-testid="stSidebar"] div[data-baseweb="select"] span {{
        color: white !important;
    }}
    section[data-testid="stSidebar"] div[data-baseweb="select"] svg {{
        fill: #94A3B8 !important;
    }}

    /* Sidebar slider styling */
    section[data-testid="stSidebar"] div[data-testid="stSlider"] {{
        padding-top: 4px;
    }}
    section[data-testid="stSidebar"] div[data-baseweb="slider"] [role="slider"] {{
        background-color: {COLORS['orange_500']} !important;
        border-color: {COLORS['orange_500']} !important;
    }}

    /* Sidebar checkbox text */
    section[data-testid="stSidebar"] div[data-testid="stCheckbox"] label p {{
        color: {COLORS['slate_200']} !important;
        font-size: 13px;
    }}

    /* Sidebar label text (Room Type, Price Range etc) */
    section[data-testid="stSidebar"] label p {{
        color: {COLORS['slate_400']} !important;
        font-size: 12.5px !important;
        font-weight: 600 !important;
    }}

    </style>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# REUSABLE HTML COMPONENT BUILDERS
# ─────────────────────────────────────────────

def hero_banner(badge_text, title_main, title_accent, subtitle):
    st.markdown(f"""
    <div class="hero-banner">
        <div class="hero-badge">{badge_text}</div>
        <div class="hero-title">{title_main} <span class="accent">{title_accent}</span></div>
        <p class="hero-subtitle">{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def section_header(eyebrow, title):
    st.markdown(f"""
    <div class="section-eyebrow">{eyebrow}</div>
    <div class="section-title">{title}</div>
    """, unsafe_allow_html=True)


def kpi_card_html(icon, icon_color, label, value, delta=None, delta_direction="flat"):
    delta_html = ""
    if delta is not None:
        arrow = "▲" if delta_direction == "up" else "▼" if delta_direction == "down" else "●"
        delta_html = f'<div class="kpi-delta {delta_direction}">{arrow} {delta}</div>'
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-icon {icon_color}">{icon}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-label">{label}</div>'
        f'{delta_html}'
        f'</div>'
    )



def kpi_row(cards: list):
    """cards = list of dicts with keys: icon, icon_color, label, value, delta, delta_direction"""
    inner = "".join(
        kpi_card_html(
            c.get("icon", "📊"),
            c.get("icon_color", "orange"),
            c.get("label", ""),
            c.get("value", ""),
            c.get("delta"),
            c.get("delta_direction", "flat"),
        )
        for c in cards
    )
    html = f'<div class="kpi-grid">{inner}</div>'
    st.markdown(html, unsafe_allow_html=True)


def chart_card_open(title, subtitle=""):
    st.markdown(f"""
    <div class="chart-card">
        <div class="chart-card-title">{title}</div>
        <div class="chart-card-subtitle">{subtitle}</div>
    """, unsafe_allow_html=True)


def chart_card_close():
    st.markdown("</div>", unsafe_allow_html=True)


def insight_box(text, icon="💡"):
    st.markdown(f"""
    <div class="insight-row">
        <div class="insight-icon">{icon}</div>
        <div>{text}</div>
    </div>
    """, unsafe_allow_html=True)


def badge(text, style="orange"):
    return f'<span class="badge badge-{style}">{text}</span>'


def style_plotly_fig(fig, height=380, title=None):
    """Apply consistent brand styling to any Plotly figure."""
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        height=height,
        font=dict(family="Inter, sans-serif", color=COLORS["navy_900"], size=12),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=40 if title else 10, b=10),
        title=dict(text=title, font=dict(size=14, color=COLORS["navy_900"])) if title else None,
        legend=dict(
            bgcolor="rgba(255,255,255,0.5)",
            bordercolor="rgba(0,0,0,0.05)",
            borderwidth=1,
        ),
        colorway=CHART_PALETTE,
    )
    fig.update_xaxes(gridcolor="rgba(148,163,184,0.15)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(148,163,184,0.15)", zeroline=False)
    return fig

def hero_banner(badge_text, title_main, title_accent, subtitle):
    html = (
        f'<div class="hero-banner">'
        f'<div class="hero-badge">{badge_text}</div>'
        f'<div class="hero-title">{title_main} <span class="accent">{title_accent}</span></div>'
        f'<p class="hero-subtitle">{subtitle}</p>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def section_header(eyebrow, title):
    html = (
        f'<div class="section-eyebrow">{eyebrow}</div>'
        f'<div class="section-title">{title}</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def chart_card_open(title, subtitle=""):
    html = (
        f'<div class="chart-card">'
        f'<div class="chart-card-title">{title}</div>'
        f'<div class="chart-card-subtitle">{subtitle}</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def chart_card_close():
    st.markdown('</div>', unsafe_allow_html=True)


def insight_box(text, icon="💡"):
    html = (
        f'<div class="insight-row">'
        f'<div class="insight-icon">{icon}</div>'
        f'<div>{text}</div>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def badge(text, style="orange"):
    return f'<span class="badge badge-{style}">{text}</span>'