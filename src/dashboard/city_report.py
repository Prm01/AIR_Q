import io, os
import pandas as pd
import numpy as np
from datetime import datetime
from fpdf import FPDF

from src.config import CITIES, AQI_BREAKPOINTS


def get_aqi_label(aqi):
    for lo, hi, lab, _ in AQI_BREAKPOINTS:
        if lo <= aqi <= hi:
            return lab
    return "Hazardous"


def get_aqi_color(aqi):
    for lo, hi, _, col in AQI_BREAKPOINTS:
        if lo <= aqi <= hi:
            return col
    return "#7e0023"


def generate_city_report(city_name, df, forecast_df=None, wards_df=None, enf_df=None):
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 24)
    pdf.set_text_color(255, 126, 0)
    pdf.cell(0, 15, f"Air Quality Report: {city_name}", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(160, 160, 180)
    pdf.cell(0, 6, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(8)

    latest = df.sort_values("Date").iloc[-1] if not df.empty else {}
    aqi = int(latest.get("AQI", 0)) if not df.empty else 0
    label = get_aqi_label(aqi)
    color = get_aqi_color(aqi)

    pdf.set_fill_color(24, 26, 40)
    pdf.rect(10, pdf.get_y(), 277, 30, "F")
    pdf.set_xy(15, pdf.get_y() + 5)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(*[int(color[i:i+2], 16) for i in (1, 3, 5)])
    pdf.cell(60, 10, f"AQI: {aqi} ({label})", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(12)

    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 7, "Key Pollutants", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(200, 200, 200)
    if not df.empty:
        for col in ["PM2.5", "PM10", "NO2", "CO", "O3", "SO2"]:
            if col in latest:
                pdf.cell(0, 5, f"{col}: {latest[col]}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 7, "30-Day Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(200, 200, 200)
    recent = df.tail(30)
    pdf.cell(0, 5, f"Average AQI: {int(recent['AQI'].mean())}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, f"Max AQI: {int(recent['AQI'].max())}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, f"Min AQI: {int(recent['AQI'].min())}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, f"Days with data: {len(recent)}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    if forecast_df is not None and not forecast_df.empty:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 7, "7-Day AQI Forecast", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(200, 200, 200)
        for _, row in forecast_df.iterrows():
            d = row.get("Date", "")
            faqi = int(row.get("AQI", 0))
            pdf.cell(0, 5, f"{d}: AQI {faqi} ({get_aqi_label(faqi)})", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(6)

    if wards_df is not None and not wards_df.empty:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 7, "Ward-Level AQI Bias (Top 5)", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(200, 200, 200)
        for _, w in wards_df.nlargest(5, "AQI_Bias").iterrows():
            pdf.cell(0, 5, f"{w['Ward_Name']}: Bias {w.get('AQI_Bias', 0):.1f}",
                     new_x="LMARGIN", new_y="NEXT")
        pdf.ln(6)

    if enf_df is not None and not enf_df.empty:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 7, "Enforcement Sites (Critical & High)", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(200, 200, 200)
        for _, s in enf_df[enf_df["Priority_Level"].isin(["Critical", "High"])].iterrows():
            pdf.cell(0, 5, f"{s.get('Site_ID', '')} | {s.get('Type', '')} | {s.get('Priority_Level', '')}",
                     new_x="LMARGIN", new_y="NEXT")

    pdf.set_text_color(100, 100, 120)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_y(-20)
    pdf.cell(0, 10, f"Uthan AIrQuality Intelligence Platform | {city_name} Report", align="C")

    buf = io.BytesIO()
    pdf.output(buf)
    buf.seek(0)
    return buf
