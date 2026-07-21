import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
from streamlit_folium import st_folium

from src.config import CITIES, AQI_BREAKPOINTS
from src.data_pipeline.generate_data import generate_city_aqi_data, generate_ward_data
from src.data_pipeline.real_data import fetch_city_data
from src.data_pipeline.satellite import get_hotspots_for_map
from src.data_pipeline.preprocess import prepare_training_data
from src.models.forecasting import AQIForecastModel
from src.models.advanced import AnomalyDetector, compute_prediction_intervals
from src.advisory.health_advisory import get_health_advisory, get_vulnerable_advisory
from src.advisory.llm_advisory import get_llm_advisory
from src.enforcement.enforcement_agent import (
    generate_enforcement_sites, prioritize_enforcement, generate_action_report,
)
from src.dashboard.utils import (
    get_aqi_color, get_aqi_label, create_aqi_gauge, create_trend_chart,
    create_pollutant_radar, create_comparison_bar, metric_card,
)
from src.dashboard.maps import (
    create_city_overview_map, create_ward_heatmap, create_enforcement_map,
)
try:
    from src.dashboard.city_report import generate_city_report
    HAS_CITY_REPORT = True
except Exception:
    HAS_CITY_REPORT = False
    generate_city_report = None
from src.dashboard.what_if import render_what_if

st.set_page_config(page_title="Urban Air Quality Intelligence", page_icon="",
                   layout="wide", initial_sidebar_state="expanded")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800;900&display=swap');
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&display=swap');

* { font-family: 'Inter', -apple-system, sans-serif; }
code, pre { font-family: 'JetBrains Mono', monospace !important; }

::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: rgba(255,255,255,0.02); }
::-webkit-scrollbar-thumb { background: rgba(255,126,0,0.25); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(255,126,0,0.5); }

.stApp {
    background: #0a0e17;
    background-image:
        radial-gradient(ellipse at 15% 40%, rgba(255, 126, 0, 0.08) 0%, transparent 55%),
        radial-gradient(ellipse at 85% 20%, rgba(0, 200, 255, 0.05) 0%, transparent 50%),
        radial-gradient(ellipse at 50% 85%, rgba(120, 0, 200, 0.04) 0%, transparent 50%);
}

@keyframes twinkle { 0% { opacity: 0.5; } 100% { opacity: 1; } }
@keyframes fadeSlideUp {
    0% { opacity: 0; transform: translateY(24px); }
    100% { opacity: 1; transform: translateY(0); }
}
@keyframes fadeIn { 0% { opacity: 0; } 100% { opacity: 1; } }
@keyframes pulse-glow {
    0%, 100% { box-shadow: 0 0 10px rgba(255,126,0,0.15); }
    50% { box-shadow: 0 0 30px rgba(255,126,0,0.35), 0 0 60px rgba(255,126,0,0.08); }
}
@keyframes gradient-shift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
@keyframes shimmer {
    0% { background-position: -200% 0; }
    100% { background-position: 200% 0; }
}
@keyframes countUp {
    from { opacity: 0; transform: scale(0.3) translateY(10px); }
    to { opacity: 1; transform: scale(1) translateY(0); }
}
@keyframes border-pulse {
    0%, 100% { border-color: rgba(255,126,0,0.2); }
    50% { border-color: rgba(255,126,0,0.7); }
}
@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-8px); }
}
@keyframes breathe {
    0%, 100% { opacity: 0.6; transform: scale(1); }
    50% { opacity: 1; transform: scale(1.08); }
}

.animate-in { animation: fadeSlideUp 0.6s cubic-bezier(0.22,1,0.36,1) both; }
.animate-in-d1 { animation: fadeSlideUp 0.6s cubic-bezier(0.22,1,0.36,1) 0.1s both; }
.animate-in-d2 { animation: fadeSlideUp 0.6s cubic-bezier(0.22,1,0.36,1) 0.2s both; }
.animate-in-d3 { animation: fadeSlideUp 0.6s cubic-bezier(0.22,1,0.36,1) 0.3s both; }
.animate-in-d4 { animation: fadeSlideUp 0.6s cubic-bezier(0.22,1,0.36,1) 0.4s both; }

.gradient-text {
    background: linear-gradient(135deg, #ff7e00, #ffaa33, #ff6b35, #ff7e00);
    background-size: 300% 300%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: gradient-shift 4s ease infinite;
    font-weight: 800;
}

.gradient-text-blue {
    background: linear-gradient(135deg, #00c8ff, #4db8ff, #00c8ff);
    background-size: 200% 200%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: gradient-shift 3s ease infinite;
}

.live-dot {
    display: inline-block; width: 10px; height: 10px;
    border-radius: 50%; background: #00e400;
    animation: breathe 2s ease-in-out infinite;
    box-shadow: 0 0 12px rgba(0,228,0,0.4);
    margin-right: 6px; vertical-align: middle;
}

.metric-glow {
    background: linear-gradient(145deg, #151b28, #1a2235);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 1.2rem;
    transition: all 0.4s cubic-bezier(0.4,0,0.2,1);
    position: relative;
    overflow: hidden;
    animation: fadeSlideUp 0.6s cubic-bezier(0.22,1,0.36,1) both;
}
.metric-glow::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; bottom: 0;
    background: linear-gradient(135deg, transparent 40%, rgba(255,126,0,0.06) 100%);
    pointer-events: none;
}
.metric-glow::after {
    content: '';
    position: absolute; top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(circle, rgba(255,126,0,0.03) 0%, transparent 60%);
    opacity: 0; transition: opacity 0.6s ease; pointer-events: none;
}
.metric-glow:hover::after { opacity: 1; }
.metric-glow:hover {
    transform: translateY(-4px) scale(1.02);
    border-color: rgba(255,126,0,0.3);
    box-shadow: 0 12px 40px rgba(255,126,0,0.15), inset 0 1px 0 rgba(255,255,255,0.1);
}

.metric-glow .value {
    font-size: 2rem; font-weight: 800; margin: 0; line-height: 1.2;
    animation: countUp 0.6s cubic-bezier(0.22,1,0.36,1) both;
}

.metric-glow .label {
    color: rgba(255,255,255,0.45); font-size: 0.75rem; font-weight: 600;
    text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 0.3rem;
}

.metric-glow .delta {
    font-size: 0.8rem; font-weight: 600; margin-top: 0.3rem;
}

.aqi-badge-xl {
    display: inline-block; padding: 0.4rem 1.5rem; border-radius: 50px;
    font-weight: 700; font-size: 1.1rem; letter-spacing: 0.5px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.3);
    animation: pulse-glow 2s ease-in-out infinite;
    position: relative;
}

.glass-card {
    background: rgba(21,27,40,0.72);
    backdrop-filter: blur(24px) saturate(1.2);
    -webkit-backdrop-filter: blur(24px) saturate(1.2);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 20px; padding: 1.5rem;
    transition: all 0.4s cubic-bezier(0.4,0,0.2,1);
    position: relative; overflow: hidden;
}
.glass-card::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.08), transparent);
}
.glass-card:hover {
    border-color: rgba(255,126,0,0.25);
    box-shadow: 0 12px 48px rgba(0,0,0,0.4), 0 0 0 1px rgba(255,126,0,0.04);
    transform: translateY(-2px);
}

.glass-card-neon {
    background: rgba(21,27,40,0.72);
    backdrop-filter: blur(24px);
    -webkit-backdrop-filter: blur(24px);
    border: 1px solid rgba(255,126,0,0.2);
    border-radius: 20px; padding: 1.5rem;
    box-shadow: 0 0 20px rgba(255,126,0,0.05), inset 0 0 20px rgba(255,126,0,0.02);
    transition: all 0.4s ease;
}
.glass-card-neon:hover {
    border-color: rgba(255,126,0,0.5);
    box-shadow: 0 0 40px rgba(255,126,0,0.15), inset 0 0 30px rgba(255,126,0,0.03);
}

.action-card {
    background: linear-gradient(135deg, rgba(21,27,40,0.9), rgba(26,34,53,0.9));
    border-radius: 14px; padding: 1rem 1.2rem; margin-bottom: 0.6rem;
    border-left: 4px solid #ff7e00;
    transition: all 0.3s cubic-bezier(0.4,0,0.2,1);
    animation: fadeSlideUp 0.5s cubic-bezier(0.22,1,0.36,1) both;
    cursor: default; position: relative; overflow: hidden;
}
.action-card::after {
    content: ''; position: absolute; top: 0; right: 0;
    width: 60px; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,126,0,0.03));
    pointer-events: none;
}
.action-card:hover {
    transform: translateX(8px) scale(1.01);
    box-shadow: 0 8px 25px rgba(0,0,0,0.4), 0 0 0 1px rgba(255,126,0,0.08);
}

.section-header {
    font-size: 1.9rem; font-weight: 800; margin-bottom: 0.3rem; letter-spacing: -0.5px;
    background: linear-gradient(135deg, #fff 60%, rgba(255,255,255,0.5));
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.section-sub {
    color: rgba(255,255,255,0.35); font-size: 0.9rem; margin-bottom: 1.5rem; font-weight: 300;
}

.main-header {
    font-size: 2.4rem; font-weight: 900; letter-spacing: -1px; line-height: 1.1;
}

div[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b0f1a 0%, #111724 100%);
    border-right: 1px solid rgba(255,255,255,0.04);
    backdrop-filter: blur(10px);
}
div[data-testid="stSidebar"] .stSelectbox label {
    color: rgba(255,255,255,0.4); font-weight: 600; font-size: 0.7rem;
    text-transform: uppercase; letter-spacing: 1.5px;
}
div[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.04) !important; }

.nav-item {
    display: flex; align-items: center; gap: 10px;
    padding: 0.6rem 1rem; border-radius: 10px;
    transition: all 0.3s ease; cursor: pointer;
    margin-bottom: 2px;
}
.nav-item:hover { background: rgba(255,126,0,0.1); }
.nav-item.active {
    background: rgba(255,126,0,0.15);
    border-left: 3px solid #ff7e00;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 0; background: rgba(21,27,40,0.5); border-radius: 14px; padding: 4px;
    backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.04);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 12px !important; padding: 0.5rem 1.2rem !important;
    font-weight: 600 !important; font-size: 0.85rem !important;
    transition: all 0.3s cubic-bezier(0.4,0,0.2,1) !important;
    color: rgba(255,255,255,0.5) !important;
}
.stTabs [data-baseweb="tab"]:hover { color: rgba(255,255,255,0.8) !important; }
.stTabs [aria-selected="true"] {
    background: rgba(255,126,0,0.15) !important; color: #ff7e00 !important;
    box-shadow: 0 4px 12px rgba(255,126,0,0.1) !important;
}

.stSelectbox > div > div {
    background: rgba(21,27,40,0.8) !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
    border-radius: 12px !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2) !important;
}
.stSelectbox > div > div:hover {
    border-color: rgba(255,126,0,0.4) !important;
    box-shadow: 0 4px 16px rgba(255,126,0,0.1) !important;
}

.stDownloadButton button, .stButton button {
    background: linear-gradient(135deg, rgba(255,126,0,0.12), rgba(255,126,0,0.06)) !important;
    border: 1px solid rgba(255,126,0,0.25) !important;
    border-radius: 12px !important;
    color: #ff7e00 !important; font-weight: 700 !important;
    font-size: 0.85rem !important;
    transition: all 0.3s cubic-bezier(0.4,0,0.2,1) !important;
    backdrop-filter: blur(10px) !important;
}
.stDownloadButton button:hover, .stButton button:hover {
    background: linear-gradient(135deg, rgba(255,126,0,0.25), rgba(255,126,0,0.12)) !important;
    box-shadow: 0 6px 24px rgba(255,126,0,0.2) !important;
    transform: translateY(-2px) !important;
    border-color: rgba(255,126,0,0.4) !important;
}

div[data-testid="stDataFrame"] {
    border: 1px solid rgba(255,255,255,0.04) !important;
    border-radius: 14px !important; overflow: hidden;
    background: rgba(21,27,40,0.4) !important;
}
.stDataFrame { border-radius: 14px !important; overflow: hidden; }

.stSlider > div > div > div { background: linear-gradient(90deg, #ff7e00, #ffaa33) !important; }
.stSlider [data-baseweb="slider"] { margin-top: 0.5rem; }
.stSlider [role="slider"] {
    background: #ff7e00 !important;
    box-shadow: 0 2px 8px rgba(255,126,0,0.3) !important;
    border: 2px solid rgba(255,255,255,0.1) !important;
}

.stSpinner > div {
    border-color: rgba(255,126,0,0.3) !important;
    border-top-color: #ff7e00 !important;
    border-width: 3px !important;
    width: 28px !important; height: 28px !important;
}

.stCheckbox { gap: 0.5rem !important; }
.stCheckbox [data-testid="stMarkdownContainer"] { color: rgba(255,255,255,0.7) !important; }
.stCheckbox [role="checkbox"] {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 4px !important;
}

.stRadio > div { gap: 0.5rem !important; }
.stRadio [role="radio"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
}

footer { display: none !important; }

.loading-pulse {
    display: inline-block; width: 10px; height: 10px; border-radius: 50%;
    background: #ff7e00;
    animation: pulse-glow 1.5s ease-in-out infinite;
    box-shadow: 0 0 8px rgba(255,126,0,0.4);
}

.stAlert {
    border-radius: 14px !important; border: none !important;
    backdrop-filter: blur(10px) !important;
}
.stAlert [data-testid="stAlertContainer"] { border-radius: 14px !important; }

.block-container { padding-top: 1.5rem !important; max-width: 90rem !important; }

h1, h2, h3, h4, h5 { letter-spacing: -0.3px; }
p { color: rgba(255,255,255,0.7); line-height: 1.6; }

[data-testid="stMetricValue"] { font-weight: 800 !important; }

.element-container iframe, .stPlotlyChart, .js-plotly-plot .plotly { border-radius: 14px !important; overflow: hidden; }

[data-testid="stExpander"] {
    border: 1px solid rgba(255,255,255,0.04) !important;
    border-radius: 14px !important;
    background: rgba(21,27,40,0.3) !important;
}
[data-testid="stExpander"]:hover { border-color: rgba(255,126,0,0.2) !important; }
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

if "city" not in st.session_state: st.session_state.city = "Delhi"
if "data_cache" not in st.session_state: st.session_state.data_cache = {}
if "model_cache" not in st.session_state: st.session_state.model_cache = {}
if "data_source" not in st.session_state: st.session_state.data_source = "Synthetic"

@st.cache_data(ttl=3600)
def load_city_data(city_name):
    with st.spinner(f"Fetching real-time data for {city_name}..."):
        df = fetch_city_data(city_name, days=1095)
    wards = generate_ward_data(city_name, num_wards=50)
    if "Source" in df.columns:
        st.session_state.data_source = df["Source"].iloc[0]
    return df, wards

@st.cache_resource(ttl=3600)
def load_model(city_name):
    df = fetch_city_data(city_name, days=1095)
    X_train, X_test, y_train, y_test, feature_cols, _ = prepare_training_data(df)
    model = AQIForecastModel(city_name=city_name)
    metrics = model.train(X_train, y_train, X_test, y_test, feature_cols)
    anomaly_detector = AnomalyDetector(contamination=0.05)
    anomaly_detector.fit(X_train, feature_cols)
    return model, metrics, anomaly_detector, feature_cols

PAGE_ICONS = {
    " Live Overview": " ",
    " AQI Forecast & Attribution": " ",
    " Geospatial Maps": " ",
    " What-If Simulator": " ",
    " City Comparison": " ",
    " Enforcement Intelligence": " ",
    " Health Advisory": " ",
}

with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding:1rem 0;">
        <div style="font-size:2.5rem; margin-bottom:0.3rem; animation: float 3s ease-in-out infinite;"> </div>
        <div style="font-size:1.3rem; font-weight:800; letter-spacing:-0.5px;">
            <span class="gradient-text">Air Quality</span>
        </div>
        <div style="font-size:0.75rem; color:rgba(255,255,255,0.3); font-weight:300; letter-spacing:2px; text-transform:uppercase;">
            Intelligence Platform
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div style="padding:0 0.5rem;">', unsafe_allow_html=True)
    city = st.selectbox("City", list(CITIES.keys()), index=0, help="Select a city to analyze",
                        label_visibility="collapsed")
    st.session_state.city = city
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<hr style="border-color:rgba(255,255,255,0.05); margin:0.8rem 0;">', unsafe_allow_html=True)

    page = st.radio("Dashboard",
        list(PAGE_ICONS.keys()),
        format_func=lambda x: f"{PAGE_ICONS[x]} {x.strip()}",
        label_visibility="collapsed",
    )

    st.markdown('<hr style="border-color:rgba(255,255,255,0.05); margin:0.8rem 0;">', unsafe_allow_html=True)

    data_source = st.session_state.get("data_source", "Synthetic")
    src_icons = {"CPCB API": " ", "aqicn scrape": " ", "Kaggle": " ", "Synthetic": "⚙"}
    src_color = {"CPCB API": "#00e400", "aqicn scrape": "#ff7e00", "Kaggle": "#1e90ff", "Synthetic": "#888"}
    sc = src_color.get(data_source, "#888")

    st.markdown(f"""
    <div style="padding:0 0.5rem;">
        <div style="background:rgba(255,255,255,0.03); border-radius:10px; padding:0.7rem; font-size:0.75rem;">
            <div style="color:rgba(255,255,255,0.3); font-weight:600; letter-spacing:1px; text-transform:uppercase; margin-bottom:0.3rem;">Data Source</div>
            <div style="display:flex; align-items:center; gap:6px;">
                <span style="font-size:1rem;">{src_icons.get(data_source, '?')}</span>
                <span style="color:{sc}; font-weight:600;">{data_source}</span>
            </div>
            <div style="color:rgba(255,255,255,0.2); font-size:0.65rem; margin-top:0.3rem;">
                {datetime.now().strftime('%d %b %Y, %H:%M')}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div style="padding:0.5rem 0.5rem 0;">', unsafe_allow_html=True)
    if st.button(" Refresh Data", width="stretch"):
        st.cache_data.clear()
        st.cache_resource.clear()
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

city = st.session_state.city
df_city, wards = load_city_data(city)
model, model_metrics, anomaly_detector, feature_cols_all = load_model(city)
latest = df_city.sort_values("Date").iloc[-1]
latest_aqi = latest["AQI"]
aqi_color = get_aqi_color(latest_aqi)
aqi_label = get_aqi_label(latest_aqi)

# ─── CHART HELPERS ──────────────────────────────────────────────────────
def _create_forecast_chart(dates, values, current_aqi, lower=None, upper=None):
    fig = go.Figure()
    all_dates = [datetime.now()] + dates
    all_values = [current_aqi] + values

    if lower is not None and upper is not None:
        all_lower = [current_aqi] + list(lower)
        all_upper = [current_aqi] + list(upper)
        fig.add_trace(go.Scatter(x=all_dates + all_dates[::-1], y=list(all_upper) + list(all_lower[::-1]),
            fill="toself", fillcolor="rgba(255,126,0,0.15)", line=dict(color="rgba(255,126,0,0)"),
            name="95% CI", showlegend=True))

    fig.add_trace(go.Scatter(x=all_dates, y=all_values,
        mode="lines+markers+text", name="Forecast",
        line=dict(color="#ff7e00", width=3, dash="dash"),
        marker=dict(size=[14] + [9] * len(values),
                     color=[get_aqi_color(current_aqi)] + [get_aqi_color(v) for v in values]),
        text=[f"{v:.0f}" for v in all_values], textposition="top center"))

    for _, (low, high, label, color) in enumerate(AQI_BREAKPOINTS):
        fig.add_hrect(y0=low, y1=high, fillcolor=color, opacity=0.04, line_width=0)

    fig.update_layout(title="", xaxis_title="", yaxis_title="AQI",
        template="plotly_dark", height=400, hovermode="x unified",
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    return fig


def _create_attribution_chart(df):
    fig = px.bar(df, y="Source", x="Contribution (%)", orientation="h",
        color="Contribution (%)", color_continuous_scale="Oranges",
        template="plotly_dark", text="Contribution (%)")
    fig.update_traces(texttemplate="%{text}%", textposition="outside", marker_line_width=0)
    fig.update_layout(height=380, yaxis={"categoryorder": "total ascending"},
        margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False)
    return fig


# ─── PAGE 1: LIVE OVERVIEW ─────────────────────────────────────────────
if " Live Overview" in page:
    st.markdown(f"""
    <div class="animate-in">
        <div class="section-header"> Live Air Quality Dashboard</div>
        <div class="section-sub">Real-time intelligence for <strong>{city}</strong> &nbsp;·&nbsp; {datetime.now().strftime("%B %d, %Y")}</div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        delta_val = latest_aqi - df_city["AQI"].iloc[-2]
        delta_sign = "+" if delta_val > 0 else ""
        delta_color = "red" if delta_val > 0 else "green"
        st.markdown(f"""
        <div class="metric-glow animate-in-d1" style="border-left:3px solid {aqi_color};">
            <div class="label">Current AQI</div>
            <div class="value" style="color:{aqi_color};">{latest_aqi}</div>
            <div class="delta" style="color:{delta_color};">{delta_sign}{delta_val} vs yesterday</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="metric-glow animate-in-d2" style="border-left:3px solid #ff7e00;">
            <div class="label">PM2.5</div>
            <div class="value" style="color:#ffaa33;">{latest['PM2.5']:.1f}</div>
            <div class="delta" style="color:rgba(255,255,255,0.3);">µg/m³</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        txt_color = "#000" if aqi_label in ["Good", "Satisfactory"] else "#fff"
        st.markdown(f"""
        <div class="metric-glow animate-in-d3" style="border-left:3px solid {aqi_color};">
            <div class="label">AQI Category</div>
            <div class="value">
                <span class="aqi-badge-xl" style="background:{aqi_color};color:{txt_color};font-size:1rem;">{aqi_label}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="metric-glow animate-in-d4" style="border-left:3px solid #1e90ff;">
            <div class="label">Forecast RMSE</div>
            <div class="value" style="color:#4db8ff;">{model_metrics['RMSE']:.1f}</div>
            <div class="delta" style="color:rgba(255,255,255,0.3);">± points accuracy</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div style="height:1rem;"></div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown('<div class="glass-card animate-in">', unsafe_allow_html=True)
        st.plotly_chart(create_aqi_gauge(latest_aqi), width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="glass-card animate-in-d1">', unsafe_allow_html=True)
        st.plotly_chart(create_trend_chart(df_city, city, days=90), width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="height:0.5rem;"></div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown('<div class="glass-card animate-in-d2">', unsafe_allow_html=True)
        st.markdown('<div class="label" style="font-size:0.9rem; margin-bottom:1rem;"> Pollutant Levels (% of severe threshold)</div>', unsafe_allow_html=True)
        thresholds = {"PM2.5": 120, "PM10": 350, "NO2": 280, "CO": 17, "O3": 208, "SO2": 800}
        pollutants = {p: min(100, latest[p] / thresholds[p] * 100) for p in thresholds}
        st.plotly_chart(create_pollutant_radar(pollutants), width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card animate-in-d3">', unsafe_allow_html=True)
        st.markdown('<div class="label" style="font-size:0.9rem; margin-bottom:1rem;"> Model Performance</div>', unsafe_allow_html=True)

        perf_cols = st.columns(4)
        perf_metrics = [
            ("RMSE", f'{model_metrics["RMSE"]:.2f}', "#ff7e00"),
            ("MAE", f'{model_metrics["MAE"]:.2f}', "#4db8ff"),
            ("R²", f'{model_metrics["R2"]:.3f}', "#00e400"),
            ("MAPE", f'{model_metrics["MAPE"]:.1f}%', "#ffaa33"),
        ]
        for i, (lbl, val, clr) in enumerate(perf_metrics):
            with perf_cols[i]:
                st.markdown(f"""
                <div style="text-align:center; padding:0.8rem 0.3rem; background:rgba(255,255,255,0.03); border-radius:10px;">
                    <div style="font-size:0.65rem; color:rgba(255,255,255,0.4); font-weight:600; text-transform:uppercase; letter-spacing:1px;">{lbl}</div>
                    <div style="font-size:1.5rem; font-weight:800; color:{clr};">{val}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown('<div style="height:0.5rem;"></div>', unsafe_allow_html=True)
        csv_data = df_city.to_csv(index=False).encode("utf-8")
        st.download_button(label=" Download AQI Data (CSV)", data=csv_data,
                           file_name=f"{city}_aqi_data.csv", mime="text/csv",
                           width="stretch")

        pdf_buf = generate_city_report(city, df_city) if HAS_CITY_REPORT else None
        if pdf_buf:
            st.download_button(label=" Download City Report (PDF)", data=pdf_buf,
                               file_name=f"{city}_AQI_Report.pdf", mime="application/pdf",
                               width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

# ─── PAGE 2: FORECAST ───────────────────────────────────────────────────
elif " AQI Forecast & Attribution" in page:
    st.markdown(f"""
    <div class="animate-in">
        <div class="section-header"> Hyperlocal AQI Forecast</div>
        <div class="section-sub">XGBoost + SHAP · 72h forecast · source attribution for <strong>{city}</strong></div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown('<div class="glass-card animate-in-d1">', unsafe_allow_html=True)
        st.markdown('<div class="label" style="font-size:0.85rem; margin-bottom:0.8rem;"> Forecast</div>', unsafe_allow_html=True)
        forecast_days = st.slider("Forecast Horizon (days)", 1, 7, 3, label_visibility="collapsed")

        df_for_train = fetch_city_data(city, days=1095)
        X_train, X_test, y_train, y_test, feature_cols_here, scaler = prepare_training_data(df_for_train)
        last_row = X_test.iloc[[-1]]
        forecast_values = model.forecast_future(last_row, days=forecast_days)
        preds, lower, upper = compute_prediction_intervals(model, X_test, percentile=95)

        dates_fc = [datetime.now() + timedelta(days=i) for i in range(1, forecast_days + 1)]
        fig_fc = _create_forecast_chart(dates_fc, forecast_values, latest_aqi,
                                         lower[:forecast_days], upper[:forecast_days])
        st.plotly_chart(fig_fc, width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card animate-in-d2">', unsafe_allow_html=True)
        st.markdown('<div class="label" style="font-size:0.85rem; margin-bottom:0.8rem;"> Source Attribution (SHAP)</div>', unsafe_allow_html=True)
        X_sample = X_test.sample(1, random_state=42)
        attribution = model.get_source_attribution(X_sample)
        if attribution:
            src_df = pd.DataFrame([{"Source": k, "Contribution (%)": v["percentage"]}
                                    for k, v in attribution.items()]).head(8)
            fig = _create_attribution_chart(src_df)
            st.plotly_chart(fig, width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="height:0.5rem;"></div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown('<div class="glass-card animate-in-d3">', unsafe_allow_html=True)
        st.markdown('<div class="label" style="font-size:0.85rem; margin-bottom:0.8rem;"> Feature Importance</div>', unsafe_allow_html=True)
        if model.model and hasattr(model.model, "feature_importances_"):
            fi_df = pd.DataFrame({"feature": feature_cols_here, "importance": model.model.feature_importances_}
                                  ).sort_values("importance", ascending=False).head(15)
            fig_fi = px.bar(fi_df, x="importance", y="feature", orientation="h",
                            color="importance", color_continuous_scale="Oranges",
                            template="plotly_dark")
            fig_fi.update_layout(height=450, margin=dict(l=10, r=10, t=20, b=10),
                                 yaxis={"categoryorder": "total ascending"})
            fig_fi.update_traces(marker_line_width=0)
            st.plotly_chart(fig_fi, width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card animate-in-d4">', unsafe_allow_html=True)
        st.markdown('<div class="label" style="font-size:0.85rem; margin-bottom:1rem;"> Confidence & Anomalies</div>', unsafe_allow_html=True)

        ci_width = float(np.mean(upper - lower))
        st.markdown(f"""
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.5rem;">
            <div style="background:rgba(255,126,0,0.08); border-radius:10px; padding:0.8rem; text-align:center;">
                <div style="font-size:0.65rem;color:rgba(255,255,255,0.4);text-transform:uppercase;letter-spacing:1px;">RMSE</div>
                <div style="font-size:1.4rem;font-weight:800;color:#ff7e00;">{model_metrics['RMSE']:.1f}</div>
            </div>
            <div style="background:rgba(0,200,255,0.08); border-radius:10px; padding:0.8rem; text-align:center;">
                <div style="font-size:0.65rem;color:rgba(255,255,255,0.4);text-transform:uppercase;letter-spacing:1px;">R² Score</div>
                <div style="font-size:1.4rem;font-weight:800;color:#4db8ff;">{model_metrics['R2']:.3f}</div>
            </div>
            <div style="background:rgba(0,228,0,0.08); border-radius:10px; padding:0.8rem; text-align:center;">
                <div style="font-size:0.65rem;color:rgba(255,255,255,0.4);text-transform:uppercase;letter-spacing:1px;">95% CI Width</div>
                <div style="font-size:1.4rem;font-weight:800;color:#00e400;">±{ci_width:.0f}</div>
            </div>
            <div style="background:rgba(255,0,0,0.08); border-radius:10px; padding:0.8rem; text-align:center;">
                <div style="font-size:0.65rem;color:rgba(255,255,255,0.4);text-transform:uppercase;letter-spacing:1px;">Anomalies</div>
                <div style="font-size:1.4rem;font-weight:800;color:#ff4444;">{anomaly_detector.detect(X_test, feature_cols_here).sum():.0f}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        anomaly_df = anomaly_detector.flag_anomalies(X_test, feature_cols_here)
        recent_anomalies = anomaly_df[anomaly_df["is_anomaly"] == 1].tail(3)
        if not recent_anomalies.empty:
            st.warning(f"⚠️ {len(recent_anomalies)} unusual AQI patterns detected")
        else:
            st.success(" No unusual patterns in recent data")
        st.markdown('</div>', unsafe_allow_html=True)

# ─── PAGE 3: GEOSPATIAL MAPS ────────────────────────────────────────────
elif " Geospatial Maps" in page:
    st.markdown(f"""
    <div class="animate-in">
        <div class="section-header"> Geospatial Air Quality Intelligence</div>
        <div class="section-sub">Interactive maps for <strong>{city}</strong> · ward AQI · enforcement · national overview</div>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs([" Ward AQI Heatmap", " Enforcement Sites", " India Overview"])

    with tab1:
        st.markdown('<div class="glass-card animate-in-d1">', unsafe_allow_html=True)
        st.markdown(f'<div class="label" style="font-size:0.85rem; margin-bottom:0.8rem;">{city} — Ward-Level AQI Heatmap</div>', unsafe_allow_html=True)
        map1 = create_ward_heatmap(wards, city)
        st_folium(map1, width=None, height=480, returned_objects=[])
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f'<div style="font-size:1.2rem; font-weight:700;">{len(wards)}</div><div style="color:rgba(255,255,255,0.4);font-size:0.75rem;">Total Wards</div>', unsafe_allow_html=True)
        with c2:
            top_wards = wards.nlargest(5, "AQI_Bias")[["Ward_Name", "AQI_Bias", "Traffic_Density", "Industrial_Density"]]
            st.dataframe(top_wards.style.applymap(lambda x: f"color: #ff7e00; font-weight:600" if isinstance(x, (int,float)) and x > 0 else "",
                                                  subset=["AQI_Bias", "Traffic_Density", "Industrial_Density"]),
                         hide_index=True, width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown('<div class="glass-card animate-in-d2">', unsafe_allow_html=True)
        st.markdown(f'<div class="label" style="font-size:0.85rem; margin-bottom:0.8rem;">{city} — Enforcement Site Map</div>', unsafe_allow_html=True)
        with st.spinner("Loading enforcement data..."):
            enf_sites = generate_enforcement_sites(city, num_sites=40)
            enf_prioritized = prioritize_enforcement(enf_sites)
        hotspots = get_hotspots_for_map(city, days=7)
        map2 = create_enforcement_map(enf_prioritized, city, hotspots)
        st_folium(map2, width=None, height=480, returned_objects=[])

        pri_count = enf_prioritized["Priority_Level"].value_counts()
        cols = st.columns(4)
        for i, (level, color) in enumerate([("Critical", "#ff0000"), ("High", "#ff7e00"), ("Medium", "#ffff00"), ("Low", "#00e400")]):
            with cols[i]:
                st.markdown(f"""
                <div style="text-align:center; padding:0.6rem; background:rgba(255,255,255,0.03); border-radius:10px; border-left:3px solid {color};">
                    <div style="font-size:0.6rem;color:rgba(255,255,255,0.4);text-transform:uppercase;letter-spacing:1px;">{level}</div>
                    <div style="font-size:1.6rem;font-weight:800;color:{color};">{int(pri_count.get(level, 0))}</div>
                </div>
                """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown('<div class="glass-card animate-in-d3">', unsafe_allow_html=True)
        st.markdown('<div class="label" style="font-size:0.85rem; margin-bottom:0.8rem;">India City Overview</div>', unsafe_allow_html=True)
        cities_data = {}
        for c_name in list(CITIES.keys())[:10]:
            c_df = generate_city_aqi_data(c_name, days=30)
            if not c_df.empty:
                cities_data[c_name] = c_df.sort_values("Date").iloc[-1].to_dict()
        map3 = create_city_overview_map(cities_data)
        st_folium(map3, width=None, height=550, returned_objects=[])
        st.markdown('</div>', unsafe_allow_html=True)

# ─── PAGE 4: WHAT-IF SIMULATOR ─────────────────────────────────────────
elif " What-If Simulator" in page:
    render_what_if()

# ─── PAGE 5: CITY COMPARISON ────────────────────────────────────────────
elif " City Comparison" in page:
    st.markdown(f"""
    <div class="animate-in">
        <div class="section-header"> Multi-City Comparative Intelligence</div>
        <div class="section-sub">Compare AQI trends across Indian cities · seasonal patterns · annual averages</div>
    </div>
    """, unsafe_allow_html=True)

    all_cities_data = {}
    with st.spinner("Loading data for all cities..."):
        for c in list(CITIES.keys())[:6]:
            all_cities_data[c] = generate_city_aqi_data(c, days=365)

    selected_cities = st.multiselect("Select cities to compare", list(CITIES.keys()),
                                     default=["Delhi", "Mumbai", "Bengaluru", "Kolkata"],
                                     label_visibility="collapsed")

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown('<div class="glass-card animate-in-d1">', unsafe_allow_html=True)
        fig_trend = go.Figure()
        for c in selected_cities:
            if c in all_cities_data:
                df_c = all_cities_data[c].sort_values("Date").tail(90)
                fig_trend.add_trace(go.Scatter(x=df_c["Date"], y=df_c["AQI"],
                    mode="lines", name=c, line=dict(width=2)))
        fig_trend.update_layout(title="90-Day AQI Trend Comparison",
            xaxis_title="", yaxis_title="AQI", template="plotly_dark",
            height=420, hovermode="x unified",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
        st.plotly_chart(fig_trend, width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card animate-in-d2">', unsafe_allow_html=True)
        monthly_avg = []
        for c in selected_cities:
            if c in all_cities_data:
                df_c = all_cities_data[c].copy()
                df_c["Month"] = df_c["Date"].dt.month
                monthly = df_c.groupby("Month")["AQI"].mean().reset_index()
                monthly["City"] = c
                monthly_avg.append(monthly)
        if monthly_avg:
            df_monthly = pd.concat(monthly_avg)
            fig_monthly = px.line(df_monthly, x="Month", y="AQI", color="City",
                title="Monthly AQI Patterns (Seasonal)", template="plotly_dark",
                height=420, markers=True)
            st.plotly_chart(fig_monthly, width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="height:0.5rem;"></div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="glass-card animate-in-d3">', unsafe_allow_html=True)
        annual_data = []
        for c in selected_cities:
            if c in all_cities_data:
                annual_data.append({"City": c, "Avg AQI": round(all_cities_data[c]["AQI"].mean(), 1)})
        if annual_data:
            df_annual = pd.DataFrame(annual_data)
            fig_bar = px.bar(df_annual, x="City", y="Avg AQI", color="City",
                text="Avg AQI", template="plotly_dark",
                color_discrete_sequence=px.colors.qualitative.Set2)
            fig_bar.update_traces(textposition="outside", marker_line_width=0)
            fig_bar.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig_bar, width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card animate-in-d4">', unsafe_allow_html=True)
        comp_city = st.selectbox("City Breakdown", selected_cities if selected_cities else ["Delhi"], label_visibility="collapsed")
        if comp_city in all_cities_data:
            df_comp = all_cities_data[comp_city]
            avg_pollutants = df_comp[["PM2.5", "PM10", "NO2", "CO", "O3", "SO2"]].mean()
            th = {"PM2.5": 120, "PM10": 350, "NO2": 280, "CO": 17, "O3": 208, "SO2": 800}
            normalized = {p: min(100, avg_pollutants[p] / th[p] * 100) for p in th}
            st.plotly_chart(create_pollutant_radar(normalized), width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

# ─── PAGE 5: ENFORCEMENT ────────────────────────────────────────────────
elif " Enforcement Intelligence" in page:
    st.markdown(f"""
    <div class="animate-in">
        <div class="section-header"> Enforcement Intelligence Agent</div>
        <div class="section-sub">AI-powered prioritization for <strong>{city}</strong> municipal corporation</div>
    </div>
    """, unsafe_allow_html=True)

    with st.spinner("Analyzing enforcement sites..."):
        sites = generate_enforcement_sites(city, num_sites=50)
        prioritized = prioritize_enforcement(sites)
        report = generate_action_report(prioritized, city)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="metric-glow animate-in-d1" style="border-left:3px solid #1e90ff;"><div class="label">Total Sites</div><div class="value" style="color:#4db8ff;">{report["total_sites"]}</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-glow animate-in-d2" style="border-left:3px solid #ff0000;"><div class="label">Critical</div><div class="value" style="color:#ff4444;">{report["critical_sites"]}</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-glow animate-in-d3" style="border-left:3px solid #ff7e00;"><div class="label">High Priority</div><div class="value" style="color:#ffaa33;">{report["high_priority_sites"]}</div></div>', unsafe_allow_html=True)
    with c4:
        compliant = len(prioritized[prioritized["Priority_Level"] == "Low"])
        st.markdown(f'<div class="metric-glow animate-in-d4" style="border-left:3px solid #00e400;"><div class="label">Compliant</div><div class="value" style="color:#00e400;">{compliant}</div></div>', unsafe_allow_html=True)

    st.markdown('<div style="height:0.5rem;"></div>', unsafe_allow_html=True)
    st.markdown('<div class="label" style="font-size:0.9rem; margin-bottom:0.8rem;"> Top Enforcement Actions</div>', unsafe_allow_html=True)

    for i, action in enumerate(report["top_actions"][:8], 1):
        pcolor = {"Critical": "#ff0000", "High": "#ff7e00", "Medium": "#ffff00", "Low": "#00e400"}.get(action["priority"], "#fff")
        delay = min(i * 0.08, 0.6)
        st.markdown(f"""
        <div class="action-card" style="border-left-color:{pcolor}; animation-delay:{delay}s;">
            <div style="display:flex; align-items:center; gap:0.5rem; margin-bottom:0.3rem;">
                <span style="background:{pcolor}; color:#000; font-weight:700; font-size:0.7rem; border-radius:6px; padding:0.1rem 0.5rem;">#{i}</span>
                <span style="color:{pcolor}; font-weight:700; font-size:0.75rem;">{action['priority']}</span>
                <span style="font-weight:700;">{action['site_id']}</span>
                <span style="color:rgba(255,255,255,0.4); font-size:0.85rem;">{action['type']}</span>
            </div>
            <div style="color:rgba(255,255,255,0.5); font-size:0.8rem; margin-bottom:0.3rem;">
                {action['estimated_emission']} tons/yr · Last inspected {action['last_inspection_days_ago']} days ago
            </div>
            <div style="color:rgba(255,255,255,0.7); font-size:0.85rem; font-style:italic;">
                {action['action']}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with st.expander(" View Full Site List"):
        display_cols = ["Site_ID", "Type", "Priority_Level", "Estimated_Emission_Tons",
                        "Violation_Severity", "Last_Inspection_Days", "Complaints_Received", "Action_Recommendation"]
        st.dataframe(prioritized[display_cols].style.applymap(
            lambda v: "color: #ff4444; font-weight: 700" if v == "Critical"
            else "color: #ff7e00; font-weight: 600" if v == "High"
            else "color: #ffff00" if v == "Medium"
            else "color: #00e400" if v == "Low" else "",
            subset=["Priority_Level"],
        ), width="stretch", hide_index=True)

# ─── PAGE 6: HEALTH ADVISORY ────────────────────────────────────────────
elif " Health Advisory" in page:
    st.markdown(f"""
    <div class="animate-in">
        <div class="section-header"> Citizen Health Risk Advisory</div>
        <div class="section-sub">Ward-level health alerts in regional languages · <strong>{city}</strong></div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 2])
    with col1:
        st.markdown('<div class="glass-card animate-in-d1">', unsafe_allow_html=True)
        st.plotly_chart(create_aqi_gauge(latest_aqi), width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown(f'<div class="glass-card animate-in-d2">', unsafe_allow_html=True)
        txt_color = "#000" if aqi_label in ["Good", "Satisfactory"] else "#fff"
        st.markdown(f'<div style="display:flex; align-items:center; gap:1rem; margin-bottom:1rem;">'
                    f'<span class="aqi-badge-xl" style="background:{aqi_color};color:{txt_color};">{aqi_label} (AQI: {latest_aqi})</span>'
                    f'<span style="color:rgba(255,255,255,0.4); font-size:0.85rem;">{city} · {datetime.now().strftime("%d %b")}</span>'
                    f'</div>', unsafe_allow_html=True)

        advisory = get_health_advisory(latest_aqi, city, language="en")
        st.markdown(f"""
        <div style="background:rgba(255,126,0,0.08); border-left:3px solid {aqi_color}; border-radius:10px; padding:1rem;">
            <div style="font-size:0.75rem; color:rgba(255,255,255,0.4); font-weight:600; letter-spacing:1px; text-transform:uppercase; margin-bottom:0.3rem;">Health Advisory</div>
            <div style="font-size:1rem; font-weight:400; line-height:1.6;">{advisory['advisory_en']}</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="height:0.5rem;"></div>', unsafe_allow_html=True)

    lang_options = {"English": "en", "Hindi": "hi", "Bengali": "bn", "Tamil": "ta",
        "Telugu": "te", "Kannada": "kn", "Marathi": "mr", "Gujarati": "gu"}

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown('<div class="glass-card animate-in-d3">', unsafe_allow_html=True)
        selected_lang = st.selectbox("Select Language", list(lang_options.keys()), index=0, label_visibility="collapsed")
        use_llm = st.toggle(" Use AI-Generated Advisory", value=False)

        if use_llm:
            with st.spinner("Generating AI advisory..."):
                llm_result = get_llm_advisory(latest_aqi, city, "PM2.5", lang_options[selected_lang], aqi_label)
            st.markdown(f"""
            <div style="background:rgba(255,126,0,0.05); border:1px solid rgba(255,126,0,0.3); border-radius:12px; padding:1.2rem; animation: fadeIn 0.5s;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                    <span style="font-weight:700; color:#ff7e00;"> AI Advisory</span>
                    <span style="font-size:0.7rem; color:rgba(255,255,255,0.3);">{llm_result['source']}</span>
                </div>
                <div style="font-size:1rem; line-height:1.7;">{llm_result['text']}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            local_advisory = get_health_advisory(latest_aqi, city, language=selected_lang)
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.08); border-radius:12px; padding:1.2rem;">
                <div style="font-weight:700; color:#ff7e00; margin-bottom:0.5rem;">{selected_lang}</div>
                <div style="font-size:1rem; line-height:1.7;">{local_advisory['advisory_preferred']}</div>
                <div style="margin-top:1rem; padding-top:0.8rem; border-top:1px solid rgba(255,255,255,0.05);">
                    <div style="font-size:0.7rem; color:rgba(255,255,255,0.3); margin-bottom:0.3rem;">City language ({CITIES[city]['lang']}):</div>
                    <div style="font-size:1rem; line-height:1.7;">{local_advisory['advisory_local']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card animate-in-d4">', unsafe_allow_html=True)
        vulnerable = get_vulnerable_advisory(latest_aqi)
        risk = vulnerable["risk_level"]
        risk_colors = {"none": "#00e400", "low": "#ffff00", "moderate": "#ff7e00",
                       "high": "#ff0000", "very_high": "#99004c", "critical": "#7e0023"}
        rc = risk_colors.get(risk, "#888")
        st.markdown(f"""
        <div style="text-align:center; margin-bottom:1rem;">
            <div style="font-size:0.65rem; color:rgba(255,255,255,0.4); font-weight:600; text-transform:uppercase; letter-spacing:2px; margin-bottom:0.3rem;">Risk Level</div>
            <span class="aqi-badge-xl" style="background:{rc}; color:#fff; font-size:0.9rem;">{risk.upper()}</span>
        </div>
        """, unsafe_allow_html=True)

        if vulnerable["advisories"]:
            for group, msg in vulnerable["advisories"].items():
                icons = {"children": "🧒", "elderly": "👴", "pregnant": "🤰", "respiratory": "🫁", "heart": "❤️"}
                st.markdown(f"""
                <div style="background:rgba(255,255,255,0.03); border-radius:10px; padding:0.7rem 0.9rem; margin-bottom:0.4rem; border-left:3px solid {rc};">
                    <div style="font-weight:700; font-size:0.9rem; margin-bottom:0.2rem;">{icons.get(group, '')} {group.title()}</div>
                    <div style="font-size:0.8rem; color:rgba(255,255,255,0.6);">{msg}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="text-align:center; padding:2rem; background:rgba(0,228,0,0.05); border-radius:12px;">
                <div style="font-size:2rem; margin-bottom:0.5rem;">✅</div>
                <div style="color:rgba(255,255,255,0.6);">No specific vulnerable group alerts needed at current AQI levels.</div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
if __name__ == "__main__":
    pass
