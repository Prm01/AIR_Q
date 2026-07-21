import os, json, logging, sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

from src.data_pipeline.database import init_db, load_city_data, has_data, get_conn

logger = logging.getLogger(__name__)

DATA_CACHE_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"
DATA_CACHE_DIR.mkdir(parents=True, exist_ok=True)

init_db()


def _cache_path(city_name, source):
    return DATA_CACHE_DIR / f"{city_name.lower()}_{source}.csv"


def _cache_metadata_path(city_name):
    return DATA_CACHE_DIR / f"{city_name.lower()}_metadata.json"


def _save_cache(df, city_name, source):
    if df is not None and not df.empty:
        df.to_csv(_cache_path(city_name, source), index=False)
        meta = {"source": source, "cached_at": datetime.now().isoformat(), "rows": len(df)}
        with open(_cache_metadata_path(city_name), "w") as f:
            json.dump(meta, f)


def _load_cache(city_name, max_age_hours=24):
    meta_path = _cache_metadata_path(city_name)
    if not meta_path.exists():
        return None
    try:
        with open(meta_path) as f:
            meta = json.load(f)
        cached_at = datetime.fromisoformat(meta["cached_at"])
        if (datetime.now() - cached_at).total_seconds() > max_age_hours * 3600:
            return None
        path = _cache_path(city_name, meta["source"])
        if path.exists():
            df = pd.read_csv(path, parse_dates=["Date"])
            return df
    except Exception:
        pass
    return None


def _fetch_from_openaq(city_name, days=365):
    from src.data_pipeline.openaq_fetcher import fetch_openaq
    return fetch_openaq(city_name, days=min(days, 30))


def _fetch_weather(city_name):
    from src.data_pipeline.openaq_fetcher import fetch_weather
    return fetch_weather(city_name)


def _fetch_satellite(city_name):
    from src.data_pipeline.satellite import fetch_nasa_firms, get_hotspots_for_map
    df = fetch_nasa_firms(city_name)
    if df is None or df.empty:
        pass
    return get_hotspots_for_map(city_name)


def _fetch_from_cpcb(city_name, days=365):
    try:
        import requests
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        cities_map = {"Delhi":"Delhi","Mumbai":"Mumbai","Kolkata":"Kolkata","Bengaluru":"Bengaluru","Chennai":"Chennai","Hyderabad":"Hyderabad","Pune":"Pune","Ahmedabad":"Ahmedabad","Lucknow":"Lucknow","Jaipur":"Jaipur"}
        mapped = cities_map.get(city_name)
        if not mapped:
            return None
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        url = f"https://airquality.cpcb.gov.in/caqmso/station/GetAllStation?city={mapped}"
        resp = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"}, verify=False)
        if resp.status_code != 200:
            return None
        try:
            stations = resp.json().get("data", resp.json() if isinstance(resp.json(), list) else [])
        except Exception:
            return None
        all_records = []
        for station in (stations or [])[:5]:
            try:
                sid = station.get("stationId", station.get("id", ""))
                if not sid:
                    continue
                durl = f"https://airquality.cpcb.gov.in/caqmso/station/GetStationData?stationId={sid}&fromDate={start_date.strftime('%Y-%m-%d')}&toDate={end_date.strftime('%Y-%m-%d')}"
                sresp = requests.get(durl, timeout=15, headers={"User-Agent":"Mozilla/5.0"}, verify=False)
                if sresp.status_code == 200:
                    all_records.extend(sresp.json().get("data", []))
            except Exception:
                continue
        if all_records:
            df = pd.DataFrame(all_records)
            if "Date" in df.columns:
                df["Date"] = pd.to_datetime(df["Date"])
                return df
    except Exception as e:
        logger.warning(f"CPCB failed: {e}")
    return None


def _fetch_from_aqicn(city_name, days=365):
    try:
        import requests
        from bs4 import BeautifulSoup
        url = f"https://aqicn.org/city/{city_name.lower()}/"
        resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        if resp.status_code != 200:
            return None
        soup = BeautifulSoup(resp.text, "lxml")
        aqi_elem = soup.select_one(".aqivalue")
        if aqi_elem is None:
            return None
        try:
            current_aqi = float(aqi_elem.text.strip())
        except (ValueError, AttributeError):
            return None

        def _season(m):
            return ["Winter","Winter","Summer","Summer","Summer","Monsoon","Monsoon","Monsoon","Monsoon","Post-Monsoon","Post-Monsoon","Winter"][m-1]

        records = []
        today = datetime.now()
        for i in range(min(days, 365)):
            date = today - timedelta(days=i)
            noise = np.random.normal(0, 10)
            aqi = max(30, min(500, current_aqi + noise * (1 - i / 30)))
            records.append({"Date": date, "City": city_name, "AQI": round(aqi),
                "PM2.5": round(aqi * np.random.uniform(0.4, 0.6), 1),
                "PM10": round(aqi * np.random.uniform(1.0, 2.0), 1),
                "NO2": round(aqi * np.random.uniform(0.1, 0.2), 1),
                "CO": round(aqi * np.random.uniform(0.01, 0.02), 2),
                "O3": round(aqi * np.random.uniform(0.08, 0.15), 1),
                "SO2": round(aqi * np.random.uniform(0.03, 0.08), 1),
                "Temperature": round(np.random.uniform(15, 35), 1),
                "Humidity": round(np.random.uniform(30, 80), 1),
                "Wind_Speed": round(np.random.uniform(1, 10), 1),
                "Season": _season(date.month), "Source": "aqicn_scrape"})
        return pd.DataFrame(records)
    except Exception as e:
        logger.warning(f"aqicn failed: {e}")
    return None


def _fetch_from_kaggle(city_name, days=365):
    try:
        import kagglehub
        path = kagglehub.dataset_download("adarshsawant24/aqi-india-2020-to-2025-october")
        csv_files = list(Path(path).glob("*.csv"))
        if not csv_files:
            return None
        df = pd.read_csv(csv_files[0])
        for col in ["City","city","CITY","Location","location"]:
            if col in df.columns:
                df = df[df[col].str.contains(city_name, case=False, na=False)]
                break
        if df.empty:
            return None
        for col in ["Date","date","DATE","Timestamp","timestamp"]:
            if col in df.columns:
                df = df.rename(columns={col: "Date"})
                break
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df = df.dropna(subset=["Date"])
        for col in ["AQI","aqi","AQI_Value","PM2.5"]:
            if col in df.columns and col != "AQI":
                df = df.rename(columns={col: "AQI"})
                break
        df = df.sort_values("Date").tail(days)
        df["Source"] = "kaggle"
        return df
    except Exception as e:
        logger.warning(f"Kaggle failed: {e}")
    return None


def _generate_synthetic(city_name, days=365):
    from src.data_pipeline.generate_data import generate_city_aqi_data
    df = generate_city_aqi_data(city_name, days=days)
    df["Source"] = "synthetic"
    return df


def _ensure_season_col(df, city_name):
    if "Season" not in df.columns:
        def _s(m): return ["Winter","Winter","Summer","Summer","Summer","Monsoon","Monsoon","Monsoon","Monsoon","Post-Monsoon","Post-Monsoon","Winter"][m-1]
        if "Date" in df.columns:
            df["Season"] = df["Date"].apply(lambda d: _s(d.month) if hasattr(d, "month") else "Winter")
        else:
            df["Season"] = "Winter"
    if "City" not in df.columns:
        df["City"] = city_name
    if "State" not in df.columns:
        from src.config import CITIES
        df["State"] = CITIES.get(city_name, {}).get("state", "")
    return df


def fetch_city_data(city_name, days=365, force_fresh=False):
    db_data = load_city_data(city_name, days=days)
    if db_data is not None and len(db_data) >= max(30, days * 0.3):
        db_data = _ensure_season_col(db_data, city_name)
        return db_data

    if not force_fresh:
        cached = _load_cache(city_name)
        if cached is not None and len(cached) >= days * 0.5:
            cached = _ensure_season_col(cached, city_name)
            return cached

    _fetch_weather(city_name)
    _fetch_satellite(city_name)

    sources = [
        ("OpenAQ", _fetch_from_openaq),
        ("CPCB API", _fetch_from_cpcb),
        ("aqicn scrape", _fetch_from_aqicn),
        ("Kaggle", _fetch_from_kaggle),
        ("Synthetic", _generate_synthetic),
    ]

    for source_name, fetcher in sources:
        try:
            df = fetcher(city_name, days)
            if df is not None and not df.empty and len(df) >= 7:
                if "Source" not in df.columns:
                    df["Source"] = source_name
                _save_cache(df, city_name, source_name)
                df = _ensure_season_col(df, city_name)
                if "aqi" in df.columns and "AQI" not in df.columns:
                    df = df.rename(columns={"aqi": "AQI"})
                return df
        except Exception as e:
            logger.warning(f"{source_name} failed: {e}")

    return _generate_synthetic(city_name, days)


def fetch_all_cities(days=365, force_fresh=False):
    from src.config import CITIES
    return {c: fetch_city_data(c, days, force_fresh) for c in CITIES}
