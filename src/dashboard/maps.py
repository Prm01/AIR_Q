import streamlit as st
import folium
from folium.plugins import HeatMap, MarkerCluster, Fullscreen
from streamlit_folium import st_folium
import numpy as np
import pandas as pd
from src.config import CITIES, AQI_BREAKPOINTS


def get_aqi_color(aqi):
    for lo, hi, lab, col in AQI_BREAKPOINTS:
        if lo <= aqi <= hi:
            return col
    return "#7e0023"


def create_city_overview_map(cities_data):
    m = folium.Map(location=[22.5, 79.0], zoom_start=5,
                   tiles="CartoDB dark_matter", control_scale=True)
    Fullscreen().add_to(m)

    for city_name, latest in cities_data.items():
        if latest is None:
            continue
        city = CITIES.get(city_name)
        if not city:
            continue
        aqi = latest.get("AQI", 0)
        color = get_aqi_color(aqi)
        folium.CircleMarker(
            location=[city["lat"], city["lon"]],
            radius=15 + aqi / 20,
            color=color, fill=True, fillColor=color, fillOpacity=0.7,
            popup=folium.Popup(
                f"<h4 style='margin:0;color:#333;'>{city_name}</h4>"
                f"<b>AQI:</b> <span style='color:{color};'>{aqi}</span><br>"
                f"<b>PM2.5:</b> {latest.get('PM2.5', 'N/A')} µg/m³",
                max_width=250),
            tooltip=f"{city_name}: AQI {aqi}",
        ).add_to(m)
    return m


def create_ward_heatmap(wards_df, city_name):
    city = CITIES.get(city_name)
    if not city:
        return folium.Map(location=[20.5, 78.9], zoom_start=5)

    m = folium.Map(location=[city["lat"], city["lon"]], zoom_start=12,
                   tiles="CartoDB dark_matter", control_scale=True)
    Fullscreen().add_to(m)

    if "AQI_Bias" in wards_df.columns:
        heat_data = [[r["Latitude"], r["Longitude"], max(0, r["AQI_Bias"] + 100)]
                     for _, r in wards_df.iterrows()]
        HeatMap(heat_data, radius=25, blur=15, gradient={
            0.2: "#00e400", 0.4: "#ffff00", 0.6: "#ff7e00",
            0.8: "#ff0000", 1.0: "#7e0023",
        }).add_to(m)

    for _, w in wards_df.iterrows():
        bias = w.get("AQI_Bias", 0)
        pop_txt = ("<b>Ward:</b> " + str(w["Ward_Name"]) +
                   "<br><b>AQI Bias:</b> " + str(round(bias, 1)) +
                   "<br><b>Population:</b> " + str(int(w.get("Population_Estimate", 0))))
        folium.CircleMarker(
            location=[w["Latitude"], w["Longitude"]],
            radius=8, color=get_aqi_color(100 + bias),
            fill=True, fillOpacity=0.5,
            popup=pop_txt, tooltip=w["Ward_Name"],
        ).add_to(m)

    return m


def create_enforcement_map(sites_df, city_name, hotspots_df=None):
    city = CITIES.get(city_name)
    if not city:
        return folium.Map(location=[20.5, 78.9], zoom_start=5)

    m = folium.Map(location=[city["lat"], city["lon"]], zoom_start=13,
                   tiles="CartoDB dark_matter", control_scale=True)
    Fullscreen().add_to(m)

    if hotspots_df is not None and not hotspots_df.empty:
        fg_hotspots = folium.FeatureGroup(name=" Satellite Thermal Anomalies", show=True).add_to(m)
        for _, h in hotspots_df.iterrows():
            conf = h.get("confidence", "low")
            radius = 10 if conf == "high" else 6 if conf == "nominal" else 3
            color = "#ff0000" if conf == "high" else "#ff7e00" if conf == "nominal" else "#ffff00"
            folium.CircleMarker(
                location=[h["latitude"], h["longitude"]],
                radius=radius, color=color, fill=True, fillOpacity=0.6,
                popup=folium.Popup(
                    f"<b>VIIRS Hotspot</b><br>"
                    f"Brightness: {h.get('brightness', 0):.1f}K<br>"
                    f"FRP: {h.get('frp', 0):.1f} MW<br>"
                    f"Confidence: {conf}", max_width=200),
                tooltip=" Thermal Anomaly"
            ).add_to(fg_hotspots)

    cluster = MarkerCluster(name=" Enforcement Sites").add_to(m)
    for _, site in sites_df.iterrows():
        p = site.get("Priority_Level", "Low")
        icon_color = "red" if p == "Critical" else "orange" if p == "High" else "green"
        icon_name = ("industry" if site.get("Type") == "Industry" else
                     "wrench" if site.get("Type") == "Construction" else
                     "fire" if site.get("Type") == "Waste Burning" else "bolt")
        pcolor = priority_colors().get(p, "#888")
        folium.Marker(
            location=[site["Latitude"], site["Longitude"]],
            icon=folium.Icon(color=icon_color, icon=icon_name, prefix="fa"),
            popup=folium.Popup(
                f"<h4 style='margin:0;color:#333;'>{site.get('Site_ID', '')}</h4>"
                f"<b>{site.get('Type', '')}</b><br>"
                f"Priority: <span style='color:{pcolor};'>{p}</span><br>"
                f"Emission: {site.get('Estimated_Emission_Tons', 0)} tons/yr",
                max_width=250),
            tooltip=f"[{p}] {site.get('Site_ID', '')}",
        ).add_to(cluster)

    folium.LayerControl().add_to(m)
    return m


def priority_colors():
    return {"Critical": "#ff0000", "High": "#ff7e00", "Medium": "#ffff00", "Low": "#00e400"}
