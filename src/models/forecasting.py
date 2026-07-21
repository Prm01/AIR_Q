import numpy as np
import pandas as pd
import xgboost as xgb
import shap
import pickle
import os
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score


class AQIForecastModel:
    def __init__(self, city_name=None):
        self.city_name = city_name
        self.model = None
        self.feature_cols = None
        self.scaler = None
        self.shap_explainer = None
        self.metrics = {}

    def train(self, X_train, y_train, X_test, y_test, feature_cols):
        self.feature_cols = feature_cols
        self.model = xgb.XGBRegressor(
            n_estimators=300,
            max_depth=8,
            learning_rate=0.08,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            early_stopping_rounds=20,
            eval_metric="rmse",
        )
        self.model.fit(
            X_train, y_train,
            eval_set=[(X_test, y_test)],
            verbose=False,
        )

        y_pred = self.model.predict(X_test)
        self.metrics = {
            "RMSE": float(np.sqrt(mean_squared_error(y_test, y_pred))),
            "MAE": float(mean_absolute_error(y_test, y_pred)),
            "R2": float(r2_score(y_test, y_pred)),
            "MAPE": float(np.mean(np.abs((y_test - y_pred) / (y_test + 1e-6)) * 100)),
        }

        self._init_shap(X_train)
        return self.metrics

    def _init_shap(self, X_train_sample):
        try:
            self.shap_explainer = shap.TreeExplainer(self.model)
        except Exception:
            self.shap_explainer = None

    def predict(self, X):
        return self.model.predict(X)

    def get_shap_values(self, X):
        if self.shap_explainer is None:
            return None, None
        shap_values = self.shap_explainer.shap_values(X)
        return shap_values, self.feature_cols

    def get_source_attribution(self, X_row):
        shap_values, features = self.get_shap_values(X_row)
        if shap_values is None:
            return {}

        shap_summary = pd.DataFrame({
            "feature": features,
            "importance": np.abs(shap_values[0]),
            "shap_value": shap_values[0],
        }).sort_values("importance", ascending=False)

        source_map = {
            "CO": "Traffic Emissions",
            "NO2": "Traffic Emissions",
            "PM2.5_Lag_1d": "Secondary Aerosols",
            "PM10_Lag_1d": "Construction Dust",
            "SO2": "Industrial Stack",
            "O3": "Secondary Aerosols",
            "PM2.5": "Secondary Aerosols",
            "PM10": "Construction Dust",
            "Temperature": "Meteorological",
            "Humidity": "Meteorological",
            "Wind_Speed": "Meteorological",
        }

        source_scores = {}
        for _, row in shap_summary.iterrows():
            matched = False
            for key, source in source_map.items():
                if key in row["feature"]:
                    source_scores[source] = source_scores.get(source, 0) + abs(row["shap_value"])
                    matched = True
                    break
            if not matched:
                source_scores[row["feature"]] = source_scores.get(row["feature"], 0) + abs(
                    row["shap_value"]
                )

        total = sum(source_scores.values()) or 1
        return {
            k: {"score": round(v, 2), "percentage": round(v / total * 100, 1)}
            for k, v in sorted(source_scores.items(), key=lambda x: x[1], reverse=True)
        }

    def forecast_future(self, last_data, days=3):
        forecasts = []
        current = last_data.copy()
        history = []

        for day in range(days):
            pred = self.model.predict(current)[0]
            forecasts.append(pred)
            history.append(pred)

            if "AQI_Lag_1d" in current.columns:
                current["AQI_Lag_1d"] = pred
            if "AQI_Lag_3d" in current.columns:
                current["AQI_Lag_3d"] = history[-2] if len(history) >= 2 else pred
            if "AQI_Lag_7d" in current.columns:
                current["AQI_Lag_7d"] = history[-3] if len(history) >= 3 else pred

            if "AQI_Rolling_3d" in current.columns:
                window = history[-2:] + [pred]
                current["AQI_Rolling_3d"] = sum(window[-3:]) / len(window[-3:])
            if "AQI_Rolling_7d" in current.columns:
                window = history[-6:] + [pred]
                current["AQI_Rolling_7d"] = sum(window[-7:]) / len(window[-7:])

        return forecasts

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump(
                {
                    "model": self.model,
                    "feature_cols": self.feature_cols,
                    "metrics": self.metrics,
                    "city_name": self.city_name,
                },
                f,
            )

    @classmethod
    def load(cls, path):
        with open(path, "rb") as f:
            data = pickle.load(f)
        instance = cls(city_name=data["city_name"])
        instance.model = data["model"]
        instance.feature_cols = data["feature_cols"]
        instance.metrics = data["metrics"]
        instance._init_shap(np.random.randn(100, len(data["feature_cols"])))
        return instance
