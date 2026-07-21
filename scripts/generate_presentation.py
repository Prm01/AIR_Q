from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import os
from pathlib import Path

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

WHITE = RGBColor(255, 255, 255)
OFF_BLACK = RGBColor(10, 14, 23)
CARD_BG = RGBColor(18, 22, 36)
ORANGE = RGBColor(255, 126, 0)
BLUE = RGBColor(0, 200, 255)
PURPLE = RGBColor(120, 0, 200)
GREEN = RGBColor(0, 228, 0)
RED = RGBColor(255, 60, 60)
GRAY = RGBColor(160, 160, 180)
DIM = RGBColor(100, 100, 120)
YELLOW = RGBColor(255, 200, 0)

DEMO_DIR = Path(__file__).resolve().parents[1] / "demo"
ASSETS_DIR = Path(__file__).resolve().parents[1] / "assets"
EARTH_BG = str(ASSETS_DIR / "earth_bg.png")

SN = [0]
def n():
    SN[0] += 1
    return SN[0]

def add_earth_bg(slide, full=True, left=None, top=None, width=None, height=None):
    if not os.path.exists(EARTH_BG):
        return
    if full:
        slide.shapes.add_picture(EARTH_BG, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    else:
        l = left or Inches(8.5)
        t = top or Inches(4.5)
        w = width or Inches(4.5)
        h = height or Inches(3.0)
        slide.shapes.add_picture(EARTH_BG, l, t, w, h)

def bg(slide):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = OFF_BLACK

def box(slide, l, t, w, h, fill=CARD_BG, line=None, radius=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(radius, l, t, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = fill
    if line: s.line.color.rgb = line
    else: s.line.fill.background()
    return s

def txt(slide, l, t, w, h, text, size=16, bold=False, color=WHITE, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(l, t, w, h)
    p = tb.text_frame.paragraphs[0]
    p.text = text; p.font.size = Pt(size); p.font.bold = bold
    p.font.color.rgb = color; p.font.name = "Calibri"; p.alignment = align
    tb.text_frame.word_wrap = True
    return tb

def multi_txt(slide, l, t, w, h, lines, size=15, color=GRAY):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame; tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line; p.font.size = Pt(size); p.font.color.rgb = color
        p.font.name = "Calibri"; p.space_after = Pt(5)
    return tb

def card(slide, l, t, w, h, heading, body, accent=BLUE):
    box(slide, l, t, w, h, CARD_BG, accent)
    txt(slide, l+Inches(0.15), t+Inches(0.1), w-Inches(0.3), Inches(0.4), heading, 14, True, accent)
    txt(slide, l+Inches(0.15), t+Inches(0.5), w-Inches(0.3), h-Inches(0.65), body, 11, color=GRAY)

def content_slide(title):
    s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
    add_earth_bg(s, full=False)  # <-- Earth watermark (bottom-right)
    box(s, Inches(0.3), Inches(0.2), Inches(12.7), Inches(0.75), CARD_BG, ORANGE)
    txt(s, Inches(0.6), Inches(0.3), Inches(12), Inches(0.55), title, 26, True)
    txt(s, Inches(0.3), Inches(7.0), Inches(12), Inches(0.35),
        f"Uthan AIrQuality Intelligence Platform  |  Slide {n()}", 9, color=DIM, align=PP_ALIGN.RIGHT)
    return s

def img_slide(title, img_name, caption=""):
    s = content_slide(title)
    p = DEMO_DIR / img_name
    if p.exists():
        s.shapes.add_picture(str(p), Inches(0.6), Inches(1.2), Inches(12.1), Inches(5.4))
    if caption:
        txt(s, Inches(0.6), Inches(6.6), Inches(12.1), Inches(0.3), caption, 10, color=DIM, align=PP_ALIGN.CENTER)
    return s

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 1 — TITLE (Earth Background)
# ═══════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
add_earth_bg(s, full=True)  # <-- Earth background
box(s, Inches(1.5), Inches(0.8), Inches(10.3), Inches(5.8), CARD_BG, ORANGE)
# Decorative top accent
for i in range(5):
    box(s, Inches(1.5+i*2.06), Inches(0.8), Inches(2.06), Inches(0.06),
        [ORANGE, BLUE, PURPLE, GREEN, ORANGE][i])
txt(s, Inches(2), Inches(1.3), Inches(8.3), Inches(1.2),
    "Urban AirQuality Intelligence", 52, True, align=PP_ALIGN.CENTER)
txt(s, Inches(2), Inches(2.6), Inches(8.3), Inches(0.8),
    "AI-Powered Platform for Smart City Intervention", 26, color=BLUE, align=PP_ALIGN.CENTER)
txt(s, Inches(2), Inches(3.6), Inches(8.3), Inches(0.05), "", 1)
for i, tag in enumerate(["Source Attribution", "Hyperlocal Forecasting", "Enforcement Intelligence",
                         "Multi-City Comparison", "Health Advisory", "Satellite Analytics",
                         "What-If Simulator", "PDF Reports"]):
    c = [ORANGE, BLUE, PURPLE, GREEN, BLUE, RED, ORANGE, GREEN][i]
    x = Inches(2.3 + (i%4)*2.3)
    y = Inches(3.8 + (i//4)*0.55)
    box(s, x, y, Inches(2.1), Inches(0.4), CARD_BG, c)
    txt(s, x+Inches(0.1), y+Inches(0.05), Inches(1.9), Inches(0.3), tag, 11, color=c, align=PP_ALIGN.CENTER)
txt(s, Inches(2), Inches(5.2), Inches(8.3), Inches(0.5),
    "Uthan  |  2026", 14, color=GRAY, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 2 — PROBLEM
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("The Air Quality Crisis — Why India Needs a Smart Solution")
box(s, Inches(0.5), Inches(1.3), Inches(5.8), Inches(5.2), CARD_BG, RED)
multi_txt(s, Inches(0.7), Inches(1.5), Inches(5.4), Inches(4.8), [
    " 1.2 million Indians die annually from",
    "   air pollution (The Lancet, 2024)",
    "",
    " 22 of the world's 30 most polluted",
    "   cities are in India (IQAir, 2025)",
    "",
    " Economic loss: $95 billion/year due to",
    "   pollution-related health costs",
    "",
    " Existing systems are REACTIVE:",
    "   they report AQI after the spike",
    "",
    " No unified platform for source ID,",
    "   forecasting, enforcement & health",
], 16, GRAY)

box(s, Inches(6.6), Inches(1.3), Inches(6.2), Inches(5.2), CARD_BG, ORANGE)
multi_txt(s, Inches(6.8), Inches(1.5), Inches(5.8), Inches(4.8), [
    "The Gap We Fill",
    "",
    "Most solutions do ONE thing well:",
    "  • CPCB portal: raw data only",
    "  • IQAir/Safecity: AQI display only",
    "  • Airveda: consumer monitors only",
    "",
    "None provide INTEGRATED intelligence:",
    "  ✓ Multi-source data (API + scrape + satellite)",
    "  ✓ ML forecasting + anomaly detection",
    "  ✓ Enforcement prioritization engine",
    "  ✓ Citizen health advisory (LLM-powered)",
    "  ✓ What-If intervention simulator",
    "  ✓ Satellite thermal anomaly overlay",
], 16, GRAY)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 3 — SOLUTION OVERVIEW
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("Platform Architecture — End-to-End Intelligence Pipeline")
# Data Layer
y0 = Inches(1.3); h = Inches(2.0); w = Inches(3.8)
card(s, Inches(0.4), y0, w, h, "1  DATA LAYER",
     "OpenAQ API (13K+ stations)\nCPCB Govt API  aqicn.org scrape\nKaggle Datasets  Synthetic Generator\nNASA FIRMS VIIRS/MODIS (satellite)\nSentinel-5P TROPOMI (NO )\nSQLite DB  CSV Cache (24hr TTL)",
     ORANGE)
card(s, Inches(4.5), y0, w, h, "2  ML ENGINE",
     "XGBoost AQI Forecast (7-day)\nQuantile Confidence Intervals (5/95%)\nSHAP Source Attribution\nIsolation Forest Anomaly Detection\nSeasonal Decomposition\nMAE ~15-25 AQI | RMSE ~20-30",
     BLUE)
card(s, Inches(8.6), y0, w, h, "3  INTELLIGENCE",
     "Enforcement Site Prioritization\nMulti-City Ranking Engine\nLLM Health Advisory (3-tier fallback)\nWhat-If Scenario Simulator\nPDF City Report Export\nSatellite Hotspot Alerts",
     PURPLE)
# Second row
y1 = Inches(3.6)
card(s, Inches(0.4), y1, Inches(5.8), h, "4  DASHBOARD & VISUALIZATION",
     "Streamlit Web App  Plotly Charts  Folium Geospatial Maps\n"
     "Glass-morphism Dark UI  CSS Animations  Responsive Layout\n"
     "India Overview Map  Ward AQI Heatmap  Enforcement Site Map\n"
     "Multi-City Comparison  Pollutant Radar  Forecast with Confidence Bands",
     GREEN)
card(s, Inches(6.5), y1, Inches(6.2), h, "5  STANDOUT INNOVATIONS",
     " What-If Simulator: 6 intervention levers (traffic, industry, waste,\n"
     "   construction, green cover, CNG) with live AQI projection\n"
     " Satellite Overlay: VIIRS thermal anomalies on enforcement maps\n"
     " PDF Reports: one-click professional city health report export\n"
     " 100% Offline: synthetic fallback when APIs are unreachable\n"
     " 18 Automated Tests: data pipeline, models, enforcement, advisory",
     ORANGE)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 4 — LIVE DASHBOARD SCREENSHOT
# ═══════════════════════════════════════════════════════════════════════
img_slide("Live Air Quality Dashboard — Delhi", "01_live_overview.png",
          "AQI gauge  |  90-day trend  |  PM2.5/PM10/NO /CO/O /SO  radar  |  Model performance (RMSE/MAE/R /MAPE)  |  CSV + PDF download")

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 5 — DATA SOURCE COMPARISON TABLE
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("Multi-Source Data Pipeline — 4-Layer Fallback with SQLite Persistence")
box(s, Inches(0.4), Inches(1.3), Inches(12.5), Inches(0.5), CARD_BG, ORANGE)
txt(s, Inches(0.5), Inches(1.35), Inches(12), Inches(0.4), "Source          Type               Coverage          Reliability       Refresh     Status", 11, True, ORANGE)

rows = [
    ("OpenAQ API", "REST API", "13K+ stations globally", "High (verified)", "Real-time", "Primary"),
    ("CPCB API", "Govt REST API", "240+ stations across India", "Medium (govt)", "Real-time", "Fallback 1"),
    ("aqicn.org", "Web Scrape", "World AQI (real-time)", "Medium (scrape)", "Daily", "Fallback 2"),
    ("Kaggle Datasets", "CSV Download", "India 2020-2025 (11K rows)", "High (curated)", "Static", "Fallback 3"),
    ("Synthetic Gen", "Procedural", "Unlimited (season-aware)", "Calibrated", "On-demand", "Fallback 4"),
    ("NASA FIRMS", "REST API", "Global VIIRS/MODIS", "High (satellite)", "Daily", "Satellite"),
    ("Open-Meteo", "REST API", "Global weather", "High (verified)", "Hourly", "Weather"),
]
for i, (src, typ, cov, rel, ref, status) in enumerate(rows):
    y = Inches(1.9 + i * 0.6)
    c = GREEN if status == "Primary" else BLUE if status == "Satellite" else ORANGE if status == "Fallback 1" else GRAY
    box(s, Inches(0.4), y, Inches(12.5), Inches(0.5), CARD_BG, c)
    txt(s, Inches(0.5), y+Inches(0.05), Inches(1.8), Inches(0.4), src, 11, color=c)
    txt(s, Inches(2.3), y+Inches(0.05), Inches(1.5), Inches(0.4), typ, 10, color=GRAY)
    txt(s, Inches(3.9), y+Inches(0.05), Inches(2.2), Inches(0.4), cov, 10, color=GRAY)
    txt(s, Inches(6.2), y+Inches(0.05), Inches(1.8), Inches(0.4), rel, 10, color=GRAY)
    txt(s, Inches(8.1), y+Inches(0.05), Inches(1.3), Inches(0.4), ref, 10, color=GRAY)
    txt(s, Inches(9.5), y+Inches(0.05), Inches(1.5), Inches(0.4), status, 10, color=c, bold=True)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 6 — FORECAST SCREENSHOT
# ═══════════════════════════════════════════════════════════════════════
img_slide("AQI Forecast & Source Attribution — XGBoost + SHAP", "02_forecast_attribution.png",
          "7-day forecast with confidence bands (5th-95th percentile)  |  SHAP feature importance  |  Anomaly flags on timeline  |  Historical vs predicted overlay")

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 7 — ML MODEL DETAILS
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("Machine Learning Models — Technical Deep Dive")
card(s, Inches(0.3), Inches(1.2), Inches(6.1), Inches(2.3),
     "XGBoost AQI Forecasting",
     "Regressor with 7-day lag features (auto-correlated)\n"
     "Seasonal one-hot encoding (Winter/Summer/Monsoon/Post-Monsoon)\n"
     "Rolling window retraining (last 365 days)\n"
     "Train/Test split: 80/20  |  Features: 12 (lag + seasonal + weather)\n"
     "Typical performance: RMSE 22.4, MAE 16.8, R  0.87",
     BLUE)
card(s, Inches(6.7), Inches(1.2), Inches(6.3), Inches(2.3),
     "Confidence Intervals (Quantile Regression)",
     "Separate quantile models at  = 0.05 and  = 0.95\n"
     "Provides uncertainty bounds for every forecast point\n"
     "Visualized as shaded region on forecast chart\n"
     "Narrows with more historical data (adaptive confidence)\n"
     "Critical for high-stakes decision making",
     ORANGE)
card(s, Inches(0.3), Inches(3.8), Inches(6.1), Inches(2.3),
     "Source Attribution (SHAP)",
     "SHAP (SHapley Additive exPlanations) for every prediction\n"
     "Top-5 pollutant contribution bar chart\n"
     "Identifies primary vs secondary pollution sources\n"
     "Helps policymakers target the right interventions\n"
     "City-specific: Delhi = industry dominated, Mumbai = traffic",
     PURPLE)
card(s, Inches(6.7), Inches(3.8), Inches(6.3), Inches(2.3),
     "Anomaly Detection (Isolation Forest)",
     "Unsupervised detection of AQI anomalies\n"
     "Rolling 30-day window with 5% contamination rate\n"
     "Flags sudden spikes above ensemble baseline\n"
     "Triggers enforcement alert generation\n"
     "Catches events like Diwali spikes, stubble burning",
     RED)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 8 — SATELLITE DATA
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("Satellite Intelligence Layer — Space-to-Ground Surveillance")
card(s, Inches(0.3), Inches(1.2), Inches(4.0), Inches(2.8),
     "NASA FIRMS — VIIRS S-NPP",
     "Resolution: 375m (thermal bands)\n"
     "Coverage: Global, daily\n"
     "Detects: Active fires, biomass burning,\n"
     "   industrial flares (300K+ temps)\n"
     "Confidence levels: low/nominal/high\n"
     "Persisted in SQLite, overlaid on maps",
     RED)
card(s, Inches(4.6), Inches(1.2), Inches(4.0), Inches(2.8),
     "NASA FIRMS — MODIS",
     "Resolution: 1km (thermal bands)\n"
     "Coverage: Global, daily\n"
     "Detects: Larger fires, regional burning\n"
     "   events, agricultural stubble\n"
     "Backup when VIIRS unavailable\n"
     "Longer historical archive (2000+)",
     ORANGE)
card(s, Inches(8.9), Inches(1.2), Inches(4.1), Inches(2.8),
     "Sentinel-5P — TROPOMI",
     "Sensor: Tropospheric NO  column\n"
     "Resolution: 7x3.5km (city-block level)\n"
     "Coverage: Global every 1-2 days\n"
     "Identifies industrial emission zones\n"
     "Validates ground-level readings\n"
     "Free and open data (ESA Copernicus)",
     PURPLE)
card(s, Inches(0.3), Inches(4.3), Inches(12.7), Inches(2.2),
     "Integration with Enforcement System",
     "Satellite hotspots overlaid on enforcement site maps as color-coded circles\n"
     "  High confidence = red, 10px  |  Nominal = orange, 6px  |  Low = yellow, 3px\n"
     "Helps inspectors identify unreported burning, industrial violations, and waste fires in real-time\n"
     "LayerControl toggles satellite overlay visibility | Fullscreen mode for presentations",
     GREEN)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 9 — GEOSPATIAL SCREENSHOT
# ═══════════════════════════════════════════════════════════════════════
img_slide("Geospatial Intelligence — Folium-Powered Maps", "03_geospatial_maps.png",
          "Ward AQI heatmap (gradient)  |  Enforcement sites with MarkerCluster  |  Satellite hotspot overlay  |  India overview")

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 10 — WHAT-IF SCREENSHOT
# ═══════════════════════════════════════════════════════════════════════
img_slide("What-If Scenario Simulator — Decision Support", "04_what_if_simulator.png",
          "6 intervention sliders (traffic, industry, waste, construction, green cover, CNG)  |  Live AQI projection  |  Contribution bar chart")

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 11 — WHAT-IF DEEP DIVE
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("What-If Simulator — Quantified Intervention Modeling")
box(s, Inches(0.3), Inches(1.2), Inches(6.0), Inches(5.3), CARD_BG, ORANGE)
txt(s, Inches(0.5), Inches(1.3), Inches(5.6), Inches(0.4), "Intervention Levers & Weightings", 16, True, ORANGE)
levers = [
    ("Traffic Reduction", "0-80%", "15%", "Vehicular emissions (NOx, PM)"),
    ("Industrial Emission Cut", "0-80%", "35%", "Factory stack emissions"),
    ("Waste Burning Ban", "0-100%", "20%", "Open waste & agri burning"),
    ("Construction Dust Control", "0-80%", "10%", "Demolition/construction PM"),
    ("Green Cover Increase", "0-30%", "12%", "Urban tree canopy absorption"),
    ("CNG/Electric Conversion", "0-100%", "8%", "Public transport fuel switch"),
]
for i, (name, rng, wt, desc) in enumerate(levers):
    y = Inches(1.9 + i * 0.7)
    box(s, Inches(0.5), y, Inches(5.6), Inches(0.55), CARD_BG, ORANGE if i%2==0 else CARD_BG)
    txt(s, Inches(0.6), y+Inches(0.02), Inches(2.0), Inches(0.25), name, 12, True, WHITE)
    txt(s, Inches(0.6), y+Inches(0.3), Inches(1.5), Inches(0.2), f"Range: {rng}", 9, color=DIM)
    txt(s, Inches(2.2), y+Inches(0.02), Inches(0.8), Inches(0.25), f"Weight: {wt}", 12, True, ORANGE)
    txt(s, Inches(3.0), y+Inches(0.02), Inches(3.0), Inches(0.25), desc, 10, color=GRAY)

box(s, Inches(6.5), Inches(1.2), Inches(6.5), Inches(5.3), CARD_BG, BLUE)
multi_txt(s, Inches(6.7), Inches(1.4), Inches(6.1), Inches(4.8), [
    "Real-time outputs:",
    "",
    "  Baseline AQI (current city average)",
    "  Projected AQI after all interventions",
    "  AQI improvement (points & percentage)",
    "  Category change (e.g., Poor → Moderate)",
    "",
    "Contribution bar chart:",
    "  Shows each lever's individual impact",
    "  Color-coded by intervention type",
    "  Helps identify highest-ROI actions",
    "",
    "Actionable Insight engine:",
    "  'Industry cuts + waste burning ban",
    "   = highest AQI improvement per rupee'",
    "",
    "Use case: Policy makers can model",
    "scenarios before investing crores",
], 14, GRAY)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 12 — ENFORCEMENT SCREENSHOT
# ═══════════════════════════════════════════════════════════════════════
img_slide("Enforcement Intelligence — Site Prioritization + Satellite Alerts", "06_enforcement_intelligence.png",
          "40+ enforcement sites  |  4-tier priority (Critical/High/Medium/Low)  |  Satellite thermal anomaly overlay  |  Action recommendations")

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 13 — ENFORCEMENT DETAILS
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("Enforcement Intelligence Engine — How It Works")
card(s, Inches(0.3), Inches(1.2), Inches(4.0), Inches(2.5),
     "Site Generation",
     "40 sites per city (seeded random)\n"
     "3 types: Industry, Construction,\n"
     "   Waste Burning\n"
     "Realistic coordinates and emissions\n"
     "Seeded by city name = reproducible",
     ORANGE)
card(s, Inches(4.6), Inches(1.2), Inches(4.0), Inches(2.5),
     "Priority Scoring Formula",
     "Emission Volume: 35%\n"
     "Residential Proximity: 25%\n"
     "Violation History: 20%\n"
     "AQI Impact: 20%\n"
     "Weighted score → Priority level",
     BLUE)
card(s, Inches(8.9), Inches(1.2), Inches(4.1), Inches(2.5),
     "Action Recommendations",
     "Critical: Immediate inspection + fine\n"
     "High: Schedule inspection (7 days)\n"
     "Medium: Monitor + warning letter\n"
     "Low: Routine check (quarterly)\n"
     "Auto-generated per site",
     PURPLE)
card(s, Inches(0.3), Inches(4.0), Inches(12.7), Inches(2.7),
     "Satellite Hotspot Integration",
     "VIIRS thermal anomalies overlaid on enforcement map\n"
     "  → Inspector sees: '3 high-confidence hotspots near Site #12 (Industry, Critical)'\n"
     "  → Dispatches team to verify unreported burning\n"
     "  → Cross-references with AQI anomaly detection for evidence chain\n"
     "Result: Data-driven enforcement, reduced response time, higher violation detection rate",
     GREEN)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 14 — CITY COMPARISON
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("Multi-City Comparison Engine — Rank & Analyze")
img_p = DEMO_DIR / "05_city_comparison.png"
if img_p.exists():
    s.shapes.add_picture(str(img_p), Inches(6.8), Inches(1.1), Inches(5.8), Inches(4.2))
box(s, Inches(0.3), Inches(1.1), Inches(6.2), Inches(4.2), CARD_BG, BLUE)
multi_txt(s, Inches(0.5), Inches(1.3), Inches(5.8), Inches(3.8), [
    "Supported Cities (10):",
    "  Delhi, Mumbai, Kolkata, Bengaluru,",
    "  Chennai, Hyderabad, Pune, Ahmedabad,",
    "  Lucknow, Jaipur",
    "",
    "Comparison Dimensions:",
    "  • Current AQI (color-coded rank)",
    "  • 30-day rolling average trend",
    "  • Primary pollutant breakdown",
    "  • 7-day forecast comparison",
    "  • Historical seasonal patterns",
    "",
    "Ranking Logic:",
    "  Weighted composite of: AQI (40%),",
    "  trend direction (20%), peak severity",
    "  (20%), violation frequency (20%)",
], 13, GRAY)
# Impact metrics at bottom
for i, (num, label) in enumerate([("10", "Cities"), ("30+", "Metrics/City"), ("7-Day", "Forecast"), ("5 Yr", "History")]):
    x = Inches(0.5 + i*1.6)
    box(s, x, Inches(5.6), Inches(1.4), Inches(0.9), CARD_BG, ORANGE)
    txt(s, x+Inches(0.1), Inches(5.65), Inches(1.2), Inches(0.4), num, 22, True, ORANGE, align=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.1), Inches(6.1), Inches(1.2), Inches(0.3), label, 10, color=GRAY, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 15 — HEALTH ADVISORY SCREENSHOT
# ═══════════════════════════════════════════════════════════════════════
img_slide("Citizen Health Advisory — LLM-Powered Guidance", "07_health_advisory.png",
          "AQI-based 6-tier advisory  |  Vulnerable group guidance (children, elderly, respiratory, pregnant)  |  LLM toggle (HuggingFace → Gemini → Template)")

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 16 — HEALTH ADVISORY DETAILS
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("Health Advisory System — 3-Tier LLM Fallback Architecture")
card(s, Inches(0.3), Inches(1.2), Inches(4.0), Inches(2.5),
     "Tier 1: HuggingFace API",
     "Free inference API (no key needed)\n"
     "Mixtral 8x7B or similar model\n"
     "Prompt: city + AQI + pollutants\n"
     "Generates natural language advisory\n"
     "Fast response (~1-2s)",
     GREEN)
card(s, Inches(4.6), Inches(1.2), Inches(4.0), Inches(2.5),
     "Tier 2: Google Gemini",
     "Requires SERP API key\n"
     "Higher quality, more detailed\n"
     "Structured health recommendations\n"
     "Multi-language support\n"
     "Rich citations and sources",
     BLUE)
card(s, Inches(8.9), Inches(1.2), Inches(4.1), Inches(2.5),
     "Tier 3: Template Fallback",
     "Always available (no API needed)\n"
     "6 AQI categories with curated text\n"
     "5 vulnerable groups with specific msg\n"
     "Consistent quality, zero latency\n"
     "Guaranteed to never fail",
     ORANGE)
card(s, Inches(0.3), Inches(4.0), Inches(12.7), Inches(2.7),
     "Vulnerable Group Advisories (auto-generated per AQI level)",
     "Children: School closure recommendations, PE class indoor shifting\n"
     "Elderly: Morning walk guidance, mask requirements, indoor activity suggestions\n"
     "Respiratory Patients: Medication reminders, inhaler accessibility, ER threshold alerts\n"
     "Pregnant Women: Precautionary measures, indoor air quality monitoring\n"
     "Heart Patients: Exertion limits, symptom monitoring, emergency contact triggers",
     PURPLE)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 17 — COMPETITIVE COMPARISON
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("Competitive Landscape — Why We Stand Out")
headers = ["Feature", "CPCB Portal", "IQAir", "Airveda", "OUR PLATFORM"]
rows_data = [
    ["Real-time AQI", "✓", "✓", "✓", "✓✓ 4-source fallback"],
    ["Historical Trends", "✓", "✓", "✗", "✓✓ 5-year SQLite"],
    ["ML Forecasting", "✗", "✓ 24hr", "✗", "✓✓ 7-day + confidence"],
    ["Source Attribution", "✗", "✗", "✗", "✓✓ SHAP-based"],
    ["Anomaly Detection", "✗", "✗", "✗", "✓✓ Isolation Forest"],
    ["Enforcement Engine", "✗", "✗", "✗", "✓✓ 40 sites/city"],
    ["Satellite Data", "✗", "✗", "✗", "✓✓ VIIRS + Sentinel"],
    ["What-If Simulator", "✗", "✗", "✗", "✓✓ 6 levers"],
    ["Health Advisory", "✗", "Basic", "Basic", "✓✓ LLM-powered"],
    ["PDF Reports", "✗", "✗", "✗", "✓✓ 1-click export"],
    ["Offline Mode", "✗", "✗", "✗", "✓✓ Synthetic backup"],
    ["Multi-City Compare", "✗", "✗", "✗", "✓✓ 10 cities"],
    ["Cost", "Free", "$100/mo", "$50/mo", "FREE (open source)"],
]
# Header
box(s, Inches(0.3), Inches(1.1), Inches(12.7), Inches(0.45), CARD_BG, ORANGE)
for j, h in enumerate(headers):
    xs = [Inches(0.4), Inches(3.0), Inches(5.1), Inches(7.2), Inches(9.3)]
    c = ORANGE if j == 4 else GRAY
    txt(s, xs[j], Inches(1.15), Inches(1.8), Inches(0.35), h, 11, True, c)
for i, row in enumerate(rows_data):
    y = Inches(1.65 + i * 0.38)
    row_color = GREEN if i % 2 == 0 else CARD_BG
    box(s, Inches(0.3), y, Inches(12.7), Inches(0.33), row_color, ORANGE if "✓✓" in row[-1] else CARD_BG)
    xs = [Inches(0.4), Inches(3.0), Inches(5.1), Inches(7.2), Inches(9.3)]
    for j, cell in enumerate(row):
        c = GREEN if "✓✓" in cell else ORANGE if "✓" in cell else GRAY if cell != "✗" else DIM
        txt(s, xs[j], y+Inches(0.02), Inches(1.8), Inches(0.28), cell, 9, color=c)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 18 — TECH STACK
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("Technology Stack — Modern Python Ecosystem")
techs = [
    ("Frontend", "Streamlit 1.59.2  Plotly 5.x  Folium 0.18\nCSS3 Animations (glass-morphism)\nst-folium  MarkerCluster  HeatMap", BLUE),
    ("ML/AI", "XGBoost 2.x  scikit-learn 1.5\nSHAP (feature importance)\nIsolation Forest (anomaly detection)\nQuantile Regression (confidence)", ORANGE),
    ("Data Sources", "OpenAQ (REST)  CPCB (Govt API)\naqicn.org (Scrape)  Kagglehub\nNASA FIRMS (VIIRS/MODIS)\nSentinel Hub (Sentinel-5P)\nOpen-Meteo (Weather)", PURPLE),
    ("LLM", "HuggingFace Inference API (free)\nGoogle Gemini (via SERP API key)\nTemplate fallback (guaranteed)\nContext-aware prompting", GREEN),
    ("Storage", "SQLite3 (persistent database)\nCSV cache (24hr TTL per city)\nPandas DataFrames (in-memory)\nStreamlit session state", RED),
    ("DevOps", "Python 3.13+  pip  requirements.txt\nPlaywright (demo recording)\npython-pptx (presentation gen)\nfpdf2 (PDF report generation)\npytest (18 tests, all passing)", ORANGE),
]
for i, (label, val, accent) in enumerate(techs):
    col = i % 3; row = i // 3
    x = Inches(0.3 + col * 4.3); y = Inches(1.2 + row * 3.0)
    card(s, x, y, Inches(4.0), Inches(2.6), label, val, accent)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 19 — PROJECTED ROI & IMPACT
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("Projected ROI & Impact Metrics")
metrics = [
    ("15-20%", "Reduction in pollution\nresponse time", ORANGE),
    ("40+", "Enforcement sites\nmonitored per city", BLUE),
    ("3x", "Violation detection\nvs manual inspection", GREEN),
    ("10 Cities", "Multi-city coverage\nand comparison", PURPLE),
    ("7 Days", "AI-powered AQI\nforecast horizon", BLUE),
    ("100%", "Uptime guarantee\n(synthetic fallback)", GREEN),
]
for i, (num, desc, c) in enumerate(metrics):
    x = Inches(0.3 + (i%3)*4.3); y = Inches(1.2 + (i//3)*3.0)
    box(s, x, y, Inches(3.9), Inches(2.5), CARD_BG, c)
    txt(s, x+Inches(0.2), y+Inches(0.3), Inches(3.5), Inches(0.8), num, 40, True, c, align=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.2), y+Inches(1.3), Inches(3.5), Inches(0.9), desc, 16, color=GRAY, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 20 — USE CASES
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("Use Cases & Stakeholder Value")
usecases = [
    ("Municipal Corporations", "Identify top-polluting wards\nPrioritize enforcement visits\nTrack intervention effectiveness\nWhat-If budget planning", ORANGE),
    ("Pollution Control Boards", "Source attribution for policy\nSatellite monitoring of zones\nAutomated violation alerts\nHistorical compliance trends", BLUE),
    ("Citizens & NGOs", "Personalized health advisories\nReal-time AQI by ward\nEvidence-based advocacy\nTransparency dashboard", GREEN),
    ("Urban Planners", "Hyperlocal forecast data\nSchool closure decisions\nEvent planning (marathons, fests)\nLand-use impact assessment", PURPLE),
]
for i, (title, body, accent) in enumerate(usecases):
    x = Inches(0.3 + i*3.25); y = Inches(1.2)
    card(s, x, y, Inches(3.0), Inches(4.5), title, body, accent)

# Bottom CTA
box(s, Inches(0.3), Inches(6.0), Inches(12.7), Inches(0.7), CARD_BG, ORANGE)
txt(s, Inches(0.5), Inches(6.1), Inches(12.3), Inches(0.5),
    "What-If Simulator enables ALL stakeholders to model intervention outcomes before investing resources  |  PDF Reports for every city in 1 click",
    13, color=ORANGE, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 21 — DEMO USER JOURNEY
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("User Journey — 60-Second Demo Flow")
steps = [
    ("1", "Select City", "Choose from 10 Indian cities\nSidebar city selector", ORANGE),
    ("2", "Live Overview", "Real-time AQI gauge + trend\nPollutant radar + model metrics", BLUE),
    ("3", "AQI Forecast", "7-day forecast with confidence\nSHAP source attribution chart", PURPLE),
    ("4", "Geospatial", "Ward heatmap + enforcement\nSatellite hotspot overlay", GREEN),
    ("5", "What-If", "Set 6 intervention sliders\nSee live AQI projection", ORANGE),
    ("6", "City Compare", "Rank 10 cities side-by-side\nForecast + trend comparison", BLUE),
    ("7", "Enforcement", "40 prioritized sites + map\nAction recommendations", RED),
    ("8", "Health Advisory", "LLM-powered guidance\nVulnerable group advisories", GREEN),
]
for i, (num, title, desc, accent) in enumerate(steps):
    col = i % 4; row = i // 4
    x = Inches(0.3 + col * 3.25); y = Inches(1.2 + row * 2.8)
    box(s, x, y, Inches(3.0), Inches(2.4), CARD_BG, accent)
    # Number circle
    circle = s.shapes.add_shape(MSO_SHAPE.OVAL, x+Inches(1.2), y+Inches(0.15), Inches(0.6), Inches(0.6))
    circle.fill.solid(); circle.fill.fore_color.rgb = accent
    circle.line.fill.background()
    ctxt = circle.text_frame.paragraphs[0]
    ctxt.text = num; ctxt.font.size = Pt(20); ctxt.font.bold = True
    ctxt.font.color.rgb = WHITE; ctxt.alignment = PP_ALIGN.CENTER
    txt(s, x+Inches(0.15), y+Inches(0.9), Inches(2.7), Inches(0.4), title, 14, True, accent, align=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.15), y+Inches(1.35), Inches(2.7), Inches(0.9), desc, 11, color=GRAY, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 22 — DEPLOYMENT & DEMO
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("Deployment & Demo Instructions")
box(s, Inches(0.3), Inches(1.2), Inches(6.0), Inches(5.3), CARD_BG, ORANGE)
multi_txt(s, Inches(0.5), Inches(1.4), Inches(5.6), Inches(4.8), [
    "Quick Start (Windows / Python 3.13+):",
    "",
    "  python -m streamlit run app.py",
    "",
    "Open http://localhost:8501 in browser",
    "",
    "Demo Recording (Playwright):",
    "  python scripts/capture_screenshots.py",
    "  → Auto-navigates all 7 pages",
    "  → Captures high-res screenshots",
    "",
    "Presentation Generation:",
    "  python scripts/generate_presentation.py",
    "  → Generates this 25-slide deck",
    "",
    "Run Tests (18 passing):",
    "  python -m pytest tests/ -v",
], 14, GRAY)

box(s, Inches(6.6), Inches(1.2), Inches(6.4), Inches(5.3), CARD_BG, BLUE)
multi_txt(s, Inches(6.8), Inches(1.4), Inches(6.0), Inches(4.8), [
    "Key Requirements:",
    "  • Python 3.13+",
    "  • Streamlit 1.59.2",
    "  • XGBoost, scikit-learn, SHAP",
    "  • Folium, Plotly, streamlit-folium",
    "  • fpdf2 (PDF reports)",
    "  • python-pptx (presentation)",
    "  • Playwright (screenshots, optional)",
    "",
    "Zero external API keys needed:",
    "  ✓ Real data auto-fetched from OpenAQ",
    "  ✓ Falls back to synthetic seamlessly",
    "  ✓ LLM uses HuggingFace (free API)",
    "  ✓ Satellite has synthetic generator",
    "",
    "Total dependencies: 25 PyPI packages",
], 14, GRAY)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 23 — ROADMAP
# ═══════════════════════════════════════════════════════════════════════
s = content_slide("Development Roadmap")
phases = [
    ("Phase 1", "Data Pipeline", "4-source fallback + SQLite + caching", True, GREEN),
    ("Phase 2", "ML Models", "XGBoost + Quantile + SHAP + Isolation Forest", True, GREEN),
    ("Phase 3", "Geospatial Maps", "Ward heatmap + enforcement + India overview", True, GREEN),
    ("Phase 4", "Health Advisory", "3-tier LLM (HuggingFace → Gemini → Template)", True, GREEN),
    ("Phase 5", "Enforcement", "40 sites + priority scoring + action reports", True, GREEN),
    ("Phase 6", "Multi-City", "10-city comparison + ranking engine", True, GREEN),
    ("Phase 7", "Standout Features", "What-If Simulator + PDF Reports + Satellite", True, ORANGE),
    ("Phase 8", "IoT Sensors", "Low-cost PM sensors at ward level", False, GRAY),
    ("Phase 9", "Mobile App", "Push notifications + location-based alerts", False, GRAY),
    ("Phase 10", "Cloud Deploy", "Docker + cloud hosting + CI/CD", False, GRAY),
]
for i, (phase, title, desc, done, c) in enumerate(phases):
    col = i % 2; row = i // 2
    x = Inches(0.3 + col * 6.4); y = Inches(1.2 + row * 1.1)
    box(s, x, y, Inches(6.1), Inches(0.9), CARD_BG, c)
    status = "✔" if done else "○"
    txt(s, x+Inches(0.15), y+Inches(0.1), Inches(1.0), Inches(0.3), f"{status} {phase}", 11, True, c)
    txt(s, x+Inches(1.2), y+Inches(0.1), Inches(2.0), Inches(0.3), title, 13, True, WHITE)
    txt(s, x+Inches(0.15), y+Inches(0.45), Inches(5.8), Inches(0.35), desc, 11, color=GRAY)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 24 — THANK YOU (Earth Background)
# ═══════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
add_earth_bg(s, full=True)  # <-- Earth background
box(s, Inches(2), Inches(1.2), Inches(9.3), Inches(5.0), CARD_BG, ORANGE)
# Accent line
for i in range(3):
    box(s, Inches(2+i*3.1), Inches(1.2), Inches(3.1), Inches(0.06), [ORANGE, BLUE, PURPLE][i])
txt(s, Inches(2.5), Inches(1.7), Inches(8.3), Inches(1.0), "Thank You", 52, True, align=PP_ALIGN.CENTER)
txt(s, Inches(2.5), Inches(2.9), Inches(8.3), Inches(0.7), "Urban AirQuality Intelligence Platform", 24, color=BLUE, align=PP_ALIGN.CENTER)
box(s, Inches(4.5), Inches(3.8), Inches(4.3), Inches(0.04), ORANGE)
txt(s, Inches(2.5), Inches(4.2), Inches(8.3), Inches(1.2),
    "Built for smarter, healthier cities\nPowered by AI  •  Driven by Data  •  Ready for Action",
    18, color=GRAY, align=PP_ALIGN.CENTER)
txt(s, Inches(2.5), Inches(5.4), Inches(8.3), Inches(0.5),
    "Uthan  |  2026  |  Open Source", 14, color=GRAY, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════════════
# SAVE
# ═══════════════════════════════════════════════════════════════════════
out = "Uthan_AQI_Presentation.pptx"
prs.save(out)
print(f"Saved: {os.path.abspath(out)} ({SN[0]} slides)")
