import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import plotly.graph_objects as go

from src.config import CITIES
from src.data_pipeline.generate_data import generate_city_aqi_data
from src.data_pipeline.real_data import fetch_city_data
from src.dashboard.utils import get_aqi_color, get_aqi_label


def render_what_if():
    st.markdown('<div class="glass-card animate-in">', unsafe_allow_html=True)
    st.markdown('<div class="label" style="font-size:0.85rem; margin-bottom:0.8rem;">Scenario Simulator — What If We Intervene?</div>', unsafe_allow_html=True)

    city = st.session_state.get("city", "Delhi")
    df = fetch_city_data(city, days=180)
    if df is None or df.empty:
        df = generate_city_aqi_data(city, days=180)

    base_aqi = int(df["AQI"].mean()) if not df.empty else 150
    base_pm25 = float(df["PM2.5"].mean()) if not df.empty else 80.0
    base_pm10 = float(df["PM10"].mean()) if not df.empty else 150.0

    st.markdown(f'<div style="margin-bottom:1rem;">Baseline (current avg): AQI <strong>{base_aqi}</strong> | PM2.5 <strong>{base_pm25:.1f}</strong> µg/m³ | PM10 <strong>{base_pm10:.1f}</strong> µg/m³</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        traffic_reduction = st.slider(" Traffic Reduction (%)", 0, 80, 20, 5, help="Reduction in vehicular traffic volume")
        industry_cut = st.slider(" Industrial Emission Cut (%)", 0, 80, 15, 5, help="Reduction in industrial emissions")
        waste_burning_ban = st.slider(" Waste Burning Reduction (%)", 0, 100, 30, 10, help="Reduction in open waste burning")
    with c2:
        construction_dust = st.slider(" Construction Dust Control (%)", 0, 80, 10, 5, help="Better dust suppression at construction sites")
        green_cover = st.slider(" Green Cover Increase (%)", 0, 30, 5, 5, help="Increase in urban tree cover / green areas")
        cng_conversion = st.slider(" CNG Conversion Rate (%)", 0, 100, 25, 10, help="Switch public transport to CNG/electric")

    traffic_impact = traffic_reduction * 0.15
    industry_impact = industry_cut * 0.35
    waste_impact = waste_burning_ban * 0.20
    construction_impact = construction_dust * 0.10
    green_impact = green_cover * 0.12
    cng_impact = cng_conversion * 0.08

    total_reduction_pct = min(traffic_impact + industry_impact + waste_impact +
                              construction_impact + green_impact + cng_impact, 70.0)
    new_aqi = max(30, int(base_aqi * (1 - total_reduction_pct / 100)))
    improvement = base_aqi - new_aqi

    st.markdown("---")
    cols = st.columns(4)
    vals = [
        (f"{base_aqi}", get_aqi_color(base_aqi), "Baseline AQI", get_aqi_label(base_aqi)),
        (f"{new_aqi}", get_aqi_color(new_aqi), "Projected AQI", get_aqi_label(new_aqi)),
    ]
    d = "↓" if improvement > 0 else "↑"
    ic = "rgb(0,228,0)" if improvement > 0 else "rgb(255,80,80)"
    vals.append((f"{d}{abs(improvement)}", ic, "Improvement", "AQI points"))
    vals.append((f"{total_reduction_pct:.1f}%", "rgba(0,200,255,0.8)", "Reduction", "overall AQI drop"))

    for i, (v, c, lbl, sub) in enumerate(vals):
        with cols[i]:
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.03);border-radius:12px;padding:1rem;text-align:center;border-left:4px solid {c};">
                <div style="font-size:0.6rem;color:rgba(255,255,255,0.3);text-transform:uppercase;">{lbl}</div>
                <div style="font-size:2.2rem;font-weight:800;color:{c};">{v}</div>
                <div style="font-size:0.7rem;color:rgba(255,255,255,0.4);">{sub}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    sources = ["Traffic", "Industry", "Waste Burning", "Construction Dust", "Green Cover", "CNG Conversion"]
    impacts = [traffic_impact, industry_impact, waste_impact, construction_impact, green_impact, cng_impact]
    colors_src = ["#ff7e00", "#ff0000", "#ff4500", "#888888", "#00e400", "#00aaff"]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=sources, y=impacts, marker_color=colors_src,
        text=[f"{v:.1f}%" for v in impacts],
        textposition="outside", textfont=dict(color="white", size=14),
        hovertemplate="%{x}: %{y:.1f}% reduction<extra></extra>",
    ))
    fig.update_layout(
        title=dict(text="Contribution to AQI Reduction by Intervention", font=dict(color="white", size=16)),
        xaxis=dict(title="", tickfont=dict(color="rgba(255,255,255,0.5)")),
        yaxis=dict(title="AQI Reduction (%)", tickfont=dict(color="rgba(255,255,255,0.5)"),
                   gridcolor="rgba(255,255,255,0.05)"),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white"), margin=dict(l=40, r=40, t=60, b=40), height=350,
    )
    st.plotly_chart(fig, width="stretch")

    st.markdown("""
    <div style="margin-top:1rem;padding:1rem;background:rgba(0,200,255,0.05);border-radius:12px;border-left:4px solid rgba(0,200,255,0.6);">
        <div style="font-size:0.85rem;font-weight:700;color:rgba(0,200,255,0.8);">Actionable Insight</div>
        <div style="font-size:0.8rem;color:rgba(255,255,255,0.6);margin-top:0.3rem;">
            Combining <strong>industrial emission cuts</strong> with <strong>waste burning reduction</strong>
            yields the highest AQI improvement per invested effort. Municipal corporations should prioritize
            these two interventions for maximum public health impact.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
