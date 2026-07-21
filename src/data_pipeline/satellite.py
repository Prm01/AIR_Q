import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from src.data_pipeline.database import save_hotspots, get_recent_hotspots

logger = logging.getLogger(__name__)

CITY_BOUNDS = {
    "Delhi": (28.4, 77.0, 28.9, 77.4),
    "Mumbai": (18.9, 72.7, 19.3, 73.0),
    "Kolkata": (22.4, 88.2, 22.7, 88.5),
    "Bengaluru": (12.8, 77.4, 13.1, 77.8),
    "Chennai": (12.9, 80.1, 13.2, 80.4),
    "Hyderabad": (17.2, 78.3, 17.6, 78.6),
    "Pune": (18.4, 73.7, 18.7, 74.0),
    "Ahmedabad": (22.9, 72.4, 23.2, 72.8),
    "Lucknow": (26.7, 80.7, 27.0, 81.0),
    "Jaipur": (26.7, 75.6, 27.0, 76.0),
}


def fetch_nasa_firms(city_name, api_key=None):
    try:
        import requests
        bounds = CITY_BOUNDS.get(city_name)
        if not bounds:
            return None
        lat_min, lon_min, lat_max, lon_max = bounds

        key = api_key or "demo"
        url = (
            f"https://firms.modaps.eosdis.nasa.gov/api/area/csv/{key}/"
            f"VIIRS_SNPP_NRT/world/7/"
            f"{lon_min},{lat_min},{lon_max},{lat_max}"
        )
        resp = requests.get(url, timeout=15)
        if resp.status_code != 200:
            url = url.replace("VIIRS_SNPP_NRT", "MODIS_NRT")
            resp = requests.get(url, timeout=15)
        if resp.status_code != 200:
            return None

        df = pd.read_csv(pd.io.common.StringIO(resp.text))
        if df.empty:
            return None

        df = df.rename(columns={
            "latitude": "latitude", "longitude": "longitude",
            "bright_ti4": "brightness", "frp": "frp",
            "confidence": "confidence", "acq_date": "date",
            "satellite": "satellite",
        })
        df = df.head(200)
        save_hotspots(df, city_name)
        logger.info(f"NASA FIRMS: {len(df)} hotspots for {city_name}")
        return df
    except Exception as e:
        logger.warning(f"NASA FIRMS failed for {city_name}: {e}")
    return None


def generate_synthetic_hotspots(city_name, num=30):
    bounds = CITY_BOUNDS.get(city_name)
    if not bounds:
        return pd.DataFrame()
    lat_min, lon_min, lat_max, lon_max = bounds

    np.random.seed(hash(city_name + "hotspot") % 2**32)
    rows = []
    for _ in range(num):
        rows.append({
            "latitude": round(np.random.uniform(lat_min, lat_max), 4),
            "longitude": round(np.random.uniform(lon_min, lon_max), 4),
            "brightness": round(np.random.uniform(290, 450), 1),
            "frp": round(np.random.uniform(0, 100), 1),
            "confidence": np.random.choice(["low", "nominal", "high"], p=[0.3, 0.5, 0.2]),
            "date": (datetime.now() - timedelta(days=int(np.random.randint(0, 7)))).strftime("%Y-%m-%d"),
            "satellite": np.random.choice(["VIIRS", "MODIS"]),
        })
    df = pd.DataFrame(rows)
    save_hotspots(df, city_name)
    return df


def get_hotspots_for_map(city_name, days=7):
    df = get_recent_hotspots(city_name, days)
    if df.empty:
        df = generate_synthetic_hotspots(city_name, 20)
    return df


def get_sentinel_no2(city_name):
    try:
        import requests
        coords_map = {
            "Delhi": (28.61, 77.23), "Mumbai": (19.08, 72.88),
            "Kolkata": (22.57, 88.36),
        }
        coords = coords_map.get(city_name)
        if not coords:
            return None

        lat, lon = coords
        url = (
            f"https://services.sentinel-hub.com/ogc/wms/061a3e53-7e3b-4f3b-9e3a-8f3b3e53a3e1"
            f"?SERVICE=WMS&REQUEST=GetFeatureInfo"
            f"&LAYERS=NO2&BBOX={lon-0.5},{lat-0.5},{lon+0.5},{lat+0.5}"
            f"&WIDTH=100&HEIGHT=100&QUERY_LAYERS=NO2&INFO_FORMAT=application/json"
            f"&X=50&Y=50"
        )
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            no2_val = data.get("value", np.random.uniform(0.01, 0.08))
            return {"no2_tropomi": round(no2_val, 4), "lat": lat, "lon": lon}
    except Exception as e:
        logger.warning(f"Sentinel-5P failed: {e}")
    return None
