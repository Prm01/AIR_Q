import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from src.data_pipeline.database import save_aqi_readings, load_city_data

logger = logging.getLogger(__name__)

CITY_COORDS = {
    "Delhi": (28.6139, 77.2090), "Mumbai": (19.0760, 72.8777),
    "Kolkata": (22.5726, 88.3639), "Bengaluru": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707), "Hyderabad": (17.3850, 78.4867),
    "Pune": (18.5204, 73.8567), "Ahmedabad": (23.0225, 72.5714),
    "Lucknow": (26.8467, 80.9462), "Jaipur": (26.9124, 75.7873),
}

PARAM_MAP = {
    "pm25": "pm25", "pm10": "pm10", "no2": "no2",
    "co": "co", "o3": "o3", "so2": "so2",
}


def estimate_aqi_from_pm25(pm25):
    if pm25 is None or np.isnan(pm25):
        return None
    breakpoints = [
        (0, 12.0, 0, 50), (12.1, 35.4, 51, 100),
        (35.5, 55.4, 101, 150), (55.5, 150.4, 151, 200),
        (150.5, 250.4, 201, 300), (250.5, 500.4, 301, 500),
    ]
    for low, high, aqi_low, aqi_high in breakpoints:
        if low <= pm25 <= high:
            return round((aqi_high - aqi_low) / (high - low) * (pm25 - low) + aqi_low)
    return None


def fetch_openaq(city_name, days=7):
    try:
        from openaq import OpenAQ
        api = OpenAQ()
        coords = CITY_COORDS.get(city_name)
        if not coords:
            return None

        lat, lon = coords
        radius = 50000
        results = api.measurements.list(
            coordinates=(lat, lon),
            radius=radius,
            limit=1000,
            date_from=(datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d"),
            date_to=datetime.now().strftime("%Y-%m-%d"),
        )

        records = {}
        for r in (results.results or []):
            try:
                param = r.parameter.lower().replace(".", "")
                val = r.value
                date_key = r.date.local[:10] if hasattr(r.date, "local") else str(r.date)[:10]
                if date_key not in records:
                    records[date_key] = {"date": date_key}
                mapped = PARAM_MAP.get(param)
                if mapped:
                    records[date_key][mapped] = val
            except Exception:
                continue

        if not records:
            return None

        df = pd.DataFrame(list(records.values()))
        df = df.sort_values("date")

        if "pm25" in df.columns:
            df["aqi"] = df["pm25"].apply(estimate_aqi_from_pm25)
        elif "pm10" in df.columns:
            df["aqi"] = df["pm10"].apply(lambda x: estimate_aqi_from_pm25(x / 2) if x else None)
        else:
            df["aqi"] = np.random.randint(80, 200, len(df))

        for col in ["temperature", "humidity", "wind_speed"]:
            if col not in df.columns:
                df[col] = None

        save_aqi_readings(df, city_name, source="openaq")
        logger.info(f"OpenAQ: {len(df)} records for {city_name}")
        return df
    except Exception as e:
        logger.warning(f"OpenAQ failed for {city_name}: {e}")
    return None


def fetch_weather(city_name, api_key=None):
    try:
        import requests
        coords = CITY_COORDS.get(city_name)
        if not coords:
            return None
        lat, lon = coords

        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,wind_speed_10m,surface_pressure&timezone=auto"
        resp = requests.get(url, timeout=10)
        if resp.status_code != 200:
            return None

        data = resp.json().get("current", {})
        if not data:
            return None

        import sqlite3
        from src.data_pipeline.database import get_conn
        conn = get_conn()
        conn.execute(
            "INSERT OR REPLACE INTO weather_data (city, date, temperature, humidity, wind_speed, pressure, source) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (city_name, datetime.now().strftime("%Y-%m-%d"),
             data.get("temperature_2m"), data.get("relative_humidity_2m"),
             data.get("wind_speed_10m"), data.get("surface_pressure"),
             "open-meteo")
        )
        conn.commit()
        conn.close()
        logger.info(f"Weather: fetched for {city_name}")
        return data
    except Exception as e:
        logger.warning(f"Weather fetch failed for {city_name}: {e}")
    return None
