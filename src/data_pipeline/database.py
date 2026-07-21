import sqlite3
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "airquality.db"


def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS aqi_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT NOT NULL,
            station TEXT,
            date TEXT NOT NULL,
            aqi REAL,
            pm25 REAL,
            pm10 REAL,
            no2 REAL,
            co REAL,
            o3 REAL,
            so2 REAL,
            temperature REAL,
            humidity REAL,
            wind_speed REAL,
            source TEXT DEFAULT 'openaq',
            fetched_at TEXT DEFAULT (datetime('now')),
            UNIQUE(city, station, date)
        );
        CREATE TABLE IF NOT EXISTS satellite_hotspots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT,
            latitude REAL,
            longitude REAL,
            brightness REAL,
            scan REAL,
            track REAL,
            satellite TEXT,
            date TEXT,
            confidence TEXT,
            frp REAL,
            source TEXT DEFAULT 'firms',
            fetched_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS weather_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT NOT NULL,
            date TEXT NOT NULL,
            temperature REAL,
            humidity REAL,
            wind_speed REAL,
            pressure REAL,
            weather_desc TEXT,
            source TEXT DEFAULT 'openweather',
            fetched_at TEXT DEFAULT (datetime('now')),
            UNIQUE(city, date)
        );
        CREATE INDEX IF NOT EXISTS idx_aqi_city ON aqi_readings(city, date);
        CREATE INDEX IF NOT EXISTS idx_hotspots_city ON satellite_hotspots(city, date);
        CREATE INDEX IF NOT EXISTS idx_weather_city ON weather_data(city, date);
    """)
    conn.commit()
    conn.close()


def save_aqi_readings(df, city, source="openaq"):
    if df is None or df.empty:
        return
    conn = get_conn()
    df = df.copy()
    df["city"] = city
    df["source"] = source
    required = {"date", "aqi", "pm25", "pm10", "no2", "co", "o3", "so2"}
    for col in required:
        if col not in df.columns:
            df[col] = None
    df.to_sql("aqi_readings", conn, if_exists="append", index=False,
              method="multi", chunksize=100)
    conn.close()


def save_hotspots(df, city):
    if df is None or df.empty:
        return
    conn = get_conn()
    df = df.copy()
    df["city"] = city
    df.to_sql("satellite_hotspots", conn, if_exists="append", index=False,
              method="multi", chunksize=100)
    conn.close()


def load_city_data(city, days=365):
    conn = get_conn()
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    query = """
        SELECT date as Date, aqi as AQI, pm25 as "PM2.5", pm10 as PM10,
               no2 as NO2, co as CO, o3 as O3, so2 as SO2,
               temperature as Temperature, humidity as Humidity,
               wind_speed as Wind_Speed, source as Source
        FROM aqi_readings
        WHERE city = ? AND date >= ?
        ORDER BY date ASC
    """
    df = pd.read_sql_query(query, conn, params=(city, cutoff))
    conn.close()
    if not df.empty:
        df["Date"] = pd.to_datetime(df["Date"])
        df["City"] = city
    return df


def get_latest_for_city(city):
    conn = get_conn()
    row = conn.execute(
        "SELECT aqi, pm25, pm10, no2, co, o3, so2 FROM aqi_readings "
        "WHERE city = ? AND aqi IS NOT NULL ORDER BY date DESC LIMIT 1",
        (city,)
    ).fetchone()
    conn.close()
    return row


def has_data(city):
    conn = get_conn()
    count = conn.execute(
        "SELECT COUNT(*) FROM aqi_readings WHERE city = ?", (city,)
    ).fetchone()[0]
    conn.close()
    return count > 50


def get_recent_hotspots(city, days=7):
    conn = get_conn()
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    df = pd.read_sql_query(
        "SELECT latitude, longitude, brightness, confidence, frp, date "
        "FROM satellite_hotspots WHERE city = ? AND date >= ?",
        conn, params=(city, cutoff)
    )
    conn.close()
    return df
