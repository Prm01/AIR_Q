import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import pandas as pd
import numpy as np
from src.data_pipeline.generate_data import generate_city_aqi_data, generate_all_city_data
from src.data_pipeline.preprocess import prepare_training_data
from src.models.forecasting import AQIForecastModel


def train_for_city(city_name, save_dir="data/models"):
    print(f"Training model for {city_name}...")
    df = generate_city_aqi_data(city_name, days=1095)
    X_train, X_test, y_train, y_test, feature_cols, scaler = prepare_training_data(df)

    model = AQIForecastModel(city_name=city_name)
    metrics = model.train(X_train, y_train, X_test, y_test, feature_cols)

    print(f"  {city_name} - RMSE: {metrics['RMSE']:.2f}, R2: {metrics['R2']:.3f}")

    os.makedirs(save_dir, exist_ok=True)
    model.save(os.path.join(save_dir, f"{city_name.lower()}_model.pkl"))
    return model, metrics


def train_all_cities():
    from src.config import CITIES
    all_metrics = {}
    for city in CITIES:
        model, metrics = train_for_city(city)
        all_metrics[city] = metrics
    return all_metrics


if __name__ == "__main__":
    all_metrics = train_all_cities()
    print("\n=== Training Summary ===")
    for city, metrics in all_metrics.items():
        print(f"{city:15s} | RMSE: {metrics['RMSE']:6.2f} | MAE: {metrics['MAE']:6.2f} | R2: {metrics['R2']:.3f}")
