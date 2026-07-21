import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from src.config import AQI_BREAKPOINTS, CITIES


def get_aqi_color(aqi):
    for low, high, label, color in AQI_BREAKPOINTS:
        if low <= aqi <= high:
            return color
    return "#7e0023"


def get_aqi_label(aqi):
    for low, high, label, color in AQI_BREAKPOINTS:
        if low <= aqi <= high:
            return label
    return "Severe"


def create_aqi_gauge(aqi, title="Current AQI"):
    label = get_aqi_label(aqi)
    color = get_aqi_color(aqi)

    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=aqi,
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": title, "font": {"size": 16}},
        delta={"reference": 100, "increasing": {"color": "red"}},
        gauge={
            "axis": {"range": [0, 500], "tickwidth": 1, "tickcolor": "darkgray"},
            "bar": {"color": color, "thickness": 0.3},
            "bgcolor": "rgba(0,0,0,0)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 50], "color": "#00e400"},
                {"range": [51, 100], "color": "#ffff00"},
                {"range": [101, 200], "color": "#ff7e00"},
                {"range": [201, 300], "color": "#ff0000"},
                {"range": [301, 400], "color": "#99004c"},
                {"range": [401, 500], "color": "#7e0023"},
            ],
        },
    ))
    fig.update_layout(height=250, margin=dict(l=10, r=10, t=50, b=10))
    return fig


def create_trend_chart(df, city_name, days=90):
    city_df = df[df["City"] == city_name].copy()
    if city_df.empty:
        return go.Figure()

    city_df = city_df.sort_values("Date").tail(days)
    colors = [get_aqi_color(x) for x in city_df["AQI"].values]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=city_df["Date"], y=city_df["AQI"],
        mode="lines+markers",
        name="AQI",
        line=dict(color="#1f77b4", width=2),
        marker=dict(color=colors, size=4),
    ))

    for _, (low, high, label, color) in enumerate(AQI_BREAKPOINTS):
        fig.add_hrect(y0=low, y1=high, fillcolor=color, opacity=0.08,
                       line_width=0, annotation_text=label if low > 0 else "")

    fig.update_layout(
        title=f"AQI Trend - {city_name} (Last {days} Days)",
        xaxis_title="Date", yaxis_title="AQI",
        hovermode="x unified", height=400,
        template="plotly_dark",
    )
    return fig


def create_pollutant_radar(pollutants_dict):
    categories = list(pollutants_dict.keys())
    values = list(pollutants_dict.values())

    fig = go.Figure(go.Scatterpolar(
        r=values + [values[0]],
        theta=categories + [categories[0]],
        fill="toself",
        name="Pollutants",
        line=dict(color="#ff7e00", width=2),
        marker=dict(color="#ff7e00"),
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, max(values) * 1.2]),
        ),
        showlegend=False,
        height=350,
        template="plotly_dark",
    )
    return fig


def create_comparison_bar(df, cities, metric="AQI"):
    latest = df[df["City"].isin(cities)].groupby("City").last().reset_index()
    fig = px.bar(
        latest, x="City", y=metric,
        color="City",
        color_discrete_sequence=px.colors.qualitative.Set2,
        title=f"{metric} Comparison Across Cities",
    )
    fig.update_layout(height=400, template="plotly_dark")
    return fig


def city_selector():
    cols = st.columns([1, 3])
    with cols[0]:
        city = st.selectbox("Select City", list(CITIES.keys()), index=0)
    return city


def metric_card(label, value, delta=None, color=None):
    style = f"background: {color or '#1e1e2e'}; padding: 1rem; border-radius: 10px; border-left: 4px solid #ff7e00;"
    delta_html = "" if delta is None else f'<br><small style="color: {"red" if delta > 0 else "green"}">{"+" if delta > 0 else ""}{delta}</small>'
    return f'<div style="{style}"><h3 style="margin:0; color:#aaa;">{label}</h3><p style="font-size: 2rem; font-weight: bold; margin:0;">{value}{delta_html}</p></div>'
