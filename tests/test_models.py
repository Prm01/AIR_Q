import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from src.data_pipeline.generate_data import generate_city_aqi_data
from src.data_pipeline.preprocess import prepare_training_data
from src.models.forecasting import AQIForecastModel
from src.models.advanced import AnomalyDetector, compute_prediction_intervals


def test_model_training():
    df = generate_city_aqi_data("Chennai", days=365)
    X_train, X_test, y_train, y_test, features, _ = prepare_training_data(df)
    model = AQIForecastModel(city_name="Chennai")
    metrics = model.train(X_train, y_train, X_test, y_test, features)
    assert "RMSE" in metrics
    assert metrics["RMSE"] > 0
    assert metrics["R2"] > 0.5


def test_forecast():
    df = generate_city_aqi_data("Pune", days=365)
    X_train, X_test, y_train, y_test, features, _ = prepare_training_data(df)
    model = AQIForecastModel()
    model.train(X_train, y_train, X_test, y_test, features)
    last = X_test.iloc[[-1]]
    forecasts = model.forecast_future(last, days=3)
    assert len(forecasts) == 3
    assert all(30 <= f <= 500 for f in forecasts)


def test_source_attribution():
    df = generate_city_aqi_data("Jaipur", days=365)
    X_train, X_test, y_train, y_test, features, _ = prepare_training_data(df)
    model = AQIForecastModel()
    model.train(X_train, y_train, X_test, y_test, features)
    attr = model.get_source_attribution(X_test.iloc[[0]])
    assert len(attr) > 0
    keys = list(attr.keys())
    assert "percentage" in attr[keys[0]]


def test_anomaly_detector():
    df = generate_city_aqi_data("Lucknow", days=365)
    X_train, X_test, y_train, y_test, features, _ = prepare_training_data(df)
    detector = AnomalyDetector(contamination=0.1)
    detector.fit(X_train, features)
    result = detector.flag_anomalies(X_test, features)
    assert "is_anomaly" in result.columns
    assert result["is_anomaly"].sum() >= 0


def test_prediction_intervals():
    df = generate_city_aqi_data("Ahmedabad", days=365)
    X_train, X_test, y_train, y_test, features, _ = prepare_training_data(df)
    model = AQIForecastModel()
    model.train(X_train, y_train, X_test, y_test, features)
    preds, lower, upper = compute_prediction_intervals(model, X_test)
    assert len(preds) == len(X_test)
    assert (lower <= preds).all()
    assert (upper >= preds).all()
