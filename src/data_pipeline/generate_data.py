import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from src.config import CITIES, SEASONS

np.random.seed(42)


def get_season(month):
    for season, months in SEASONS.items():
        if month in months:
            return season
    return "Winter"


def generate_city_aqi_data(city_name, days=1095):
    city = CITIES[city_name]
    base_aqi = {
        "Delhi": 210, "Mumbai": 130, "Kolkata": 160, "Bengaluru": 80,
        "Chennai": 85, "Hyderabad": 95, "Pune": 100, "Ahmedabad": 120,
        "Lucknow": 180, "Jaipur": 140,
    }
    base = base_aqi.get(city_name, 100)

    dates = [datetime(2022, 1, 1) + timedelta(days=i) for i in range(days)]
    data = []

    for date in dates:
        month = date.month
        season = get_season(month)

        season_factor = {"Winter": 1.4, "Summer": 0.8, "Monsoon": 0.6, "Post-Monsoon": 1.1}
        day_noise = np.random.normal(0, 15)
        weekly_pattern = 1 + 0.1 * np.sin(2 * np.pi * date.weekday() / 7)

        aqi = base * season_factor[season] * weekly_pattern + day_noise
        aqi = max(30, min(500, aqi))

        pm25 = aqi * np.random.uniform(0.5, 0.7) + np.random.normal(0, 5)
        pm10 = pm25 * np.random.uniform(1.5, 2.5)
        no2 = aqi * np.random.uniform(0.15, 0.25) + np.random.normal(0, 3)
        co = pm25 * np.random.uniform(0.015, 0.025) + np.random.normal(0, 0.2)
        o3 = aqi * np.random.uniform(0.1, 0.2) + np.random.normal(0, 5)
        so2 = aqi * np.random.uniform(0.05, 0.1) + np.random.normal(0, 2)

        temp = {"Winter": np.random.uniform(5, 20), "Summer": np.random.uniform(28, 45),
                "Monsoon": np.random.uniform(24, 35), "Post-Monsoon": np.random.uniform(18, 30)}
        humidity = {"Winter": np.random.uniform(40, 70), "Summer": np.random.uniform(20, 50),
                    "Monsoon": np.random.uniform(70, 95), "Post-Monsoon": np.random.uniform(50, 80)}
        wind_speed = {"Winter": np.random.uniform(1, 5), "Summer": np.random.uniform(2, 8),
                      "Monsoon": np.random.uniform(5, 15), "Post-Monsoon": np.random.uniform(2, 6)}

        data.append({
            "Date": date,
            "City": city_name,
            "State": city["state"],
            "AQI": round(aqi),
            "PM2.5": round(pm25, 1),
            "PM10": round(pm10, 1),
            "NO2": round(no2, 1),
            "CO": round(co, 2),
            "O3": round(o3, 1),
            "SO2": round(so2, 1),
            "Temperature": round(temp[season], 1),
            "Humidity": round(humidity[season], 1),
            "Wind_Speed": round(wind_speed[season], 1),
            "Season": season,
        })

    return pd.DataFrame(data)


def generate_ward_data(city_name, num_wards=50):
    city = CITIES[city_name]
    lat_min, lat_max = city["lat"] - 0.15, city["lat"] + 0.15
    lon_min, lon_max = city["lon"] - 0.15, city["lon"] + 0.15

    wards = []
    for i in range(num_wards):
        ward_aqi_bias = np.random.normal(0, 30)
        traffic_density = np.random.uniform(0, 1)
        industrial_density = np.random.uniform(0, 1)
        construction_activity = np.random.uniform(0, 1)
        green_cover = np.random.uniform(0, 0.4)

        wards.append({
            "Ward_ID": f"{city_name[:3].upper()}-{i+1:03d}",
            "Ward_Name": f"Ward {i+1}",
            "City": city_name,
            "Latitude": round(np.random.uniform(lat_min, lat_max), 4),
            "Longitude": round(np.random.uniform(lon_min, lon_max), 4),
            "AQI_Bias": round(ward_aqi_bias, 1),
            "Traffic_Density": round(traffic_density, 3),
            "Industrial_Density": round(industrial_density, 3),
            "Construction_Activity": round(construction_activity, 3),
            "Green_Cover": round(green_cover, 3),
            "Population_Estimate": int(np.random.randint(10000, 150000)),
            "Num_Hospitals": int(np.random.randint(0, 8)),
            "Num_Schools": int(np.random.randint(1, 20)),
        })

    return pd.DataFrame(wards)


def generate_all_city_data():
    all_data = []
    for city in CITIES:
        df = generate_city_aqi_data(city)
        all_data.append(df)
    return pd.concat(all_data, ignore_index=True)
