import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pandas as pd
import numpy as np
from src.data_pipeline.generate_data import generate_city_aqi_data, generate_ward_data
from src.data_pipeline.preprocess import prepare_training_data


def test_generate_city_data():
    df = generate_city_aqi_data("Delhi", days=100)
    assert len(df) == 100
    assert "AQI" in df.columns
    assert "PM2.5" in df.columns
    assert "City" in df.columns
    assert df["City"].iloc[0] == "Delhi"
    assert df["AQI"].between(30, 500).all()


def test_generate_ward_data():
    wards = generate_ward_data("Mumbai", num_wards=25)
    assert len(wards) == 25
    assert "Ward_ID" in wards.columns
    assert "Traffic_Density" in wards.columns
    assert wards["Traffic_Density"].between(0, 1).all()


def test_prepare_training_data():
    df = generate_city_aqi_data("Bengaluru", days=365)
    X_train, X_test, y_train, y_test, features, scaler = prepare_training_data(df)
    assert len(X_train) > len(X_test)
    assert len(features) > 10
    assert len(y_train) == len(X_train)
    assert len(y_test) == len(X_test)
    assert "Month" in X_train.columns


def test_seasonal_pattern():
    df = generate_city_aqi_data("Delhi", days=365)
    df["Month"] = pd.to_datetime(df["Date"]).dt.month
    winter = df[df["Month"].isin([12, 1, 2])]["AQI"].mean()
    summer = df[df["Month"].isin([3, 4, 5])]["AQI"].mean()
    assert winter > summer
