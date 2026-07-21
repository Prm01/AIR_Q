import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


class AnomalyDetector:
    def __init__(self, contamination=0.05):
        self.model = IsolationForest(
            n_estimators=100,
            contamination=contamination,
            random_state=42,
            bootstrap=True,
        )
        self.fitted = False

    def fit(self, df, feature_cols):
        self.model.fit(df[feature_cols])
        self.fitted = True

    def detect(self, df, feature_cols):
        if not self.fitted:
            return np.zeros(len(df))
        preds = self.model.predict(df[feature_cols])
        return np.where(preds == -1, 1, 0)

    def flag_anomalies(self, df, feature_cols):
        anomalies = self.detect(df, feature_cols)
        result = df.copy()
        result["is_anomaly"] = anomalies
        if "AQI" in result.columns:
            result["alert"] = result.apply(
                lambda r: "⚠️ Unusual AQI spike detected!" if r["is_anomaly"]
                else "Normal", axis=1
            )
        return result


def compute_prediction_intervals(model, X, percentile=95):
    try:
        from xgboost import XGBRegressor

        alpha = (100 - percentile) / 100
        q_low = XGBRegressor(
            n_estimators=100, max_depth=6, learning_rate=0.08,
            objective="reg:quantileerror", quantile_alpha=alpha / 2,
            random_state=42,
        )
        q_high = XGBRegressor(
            n_estimators=100, max_depth=6, learning_rate=0.08,
            objective="reg:quantileerror", quantile_alpha=1 - alpha / 2,
            random_state=42,
        )

        q_low.fit(X, model.model.predict(X))
        q_high.fit(X, model.model.predict(X))

        preds = model.model.predict(X)
        lower = q_low.predict(X)
        upper = q_high.predict(X)

        return preds, np.minimum(lower, preds), np.maximum(upper, preds)
    except Exception:
        preds = model.model.predict(X)
        std = np.std(preds) * 1.5
        return preds, preds - std, preds + std
