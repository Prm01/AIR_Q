# AIR_Q — Urban AirQuality Intelligence Platform

AI-powered platform for smart city air quality intervention.

## Features

- **Multi-Source Data Pipeline**: OpenAQ, CPCB, aqicn.org, Kaggle, NASA FIRMS (satellite)
- **ML Forecasting**: XGBoost 7-day AQI forecast with confidence intervals
- **Source Attribution**: SHAP-based pollutant contribution analysis
- **Anomaly Detection**: Isolation Forest for spike detection
- **Enforcement Intelligence**: 40+ prioritized enforcement sites per city
- **Satellite Overlay**: VIIRS/MODIS thermal anomalies on maps
- **What-If Simulator**: 6 intervention levers with live AQI projection
- **Health Advisory**: LLM-powered (HuggingFace → Gemini → Template)
- **PDF Reports**: One-click city health report export
- **Multi-City Comparison**: 10 Indian cities side-by-side

## Quick Start

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## Demo Screenshots

View the `demo/` folder or run `python scripts/capture_screenshots.py`.

## Tech Stack

Streamlit • XGBoost • scikit-learn • SHAP • Folium • Plotly • SQLite • NASA FIRMS • OpenAQ
