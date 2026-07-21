import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler


def create_features(df):
    X = df.copy()
    X["Month"] = X["Date"].dt.month
    X["Day"] = X["Date"].dt.day
    X["DayOfWeek"] = X["Date"].dt.dayofweek
    X["IsWeekend"] = X["DayOfWeek"].isin([5, 6]).astype(int)
    X["DayOfYear"] = X["Date"].dt.dayofyear

    season_dummies = pd.get_dummies(X["Season"], prefix="Season")
    X = pd.concat([X, season_dummies], axis=1)

    for lag in [1, 3, 7]:
        X[f"AQI_Lag_{lag}d"] = X["AQI"].shift(lag)

    for col in ["PM2.5", "PM10", "NO2", "CO", "O3", "SO2"]:
        for lag in [1, 3]:
            X[f"{col}_Lag_{lag}d"] = X[col].shift(lag)

    X["AQI_Rolling_3d"] = X["AQI"].rolling(3).mean()
    X["AQI_Rolling_7d"] = X["AQI"].rolling(7).mean()

    return X


def prepare_training_data(df, target_col="AQI", test_size=0.2):
    df = df.sort_values("Date").reset_index(drop=True)
    df = create_features(df)

    drop_cols = ["Date", "City", "State", "Season", "Source"]
    feature_cols = [c for c in df.columns if c not in drop_cols and c != target_col]

    df_clean = df.dropna().reset_index(drop=True)

    X = df_clean[feature_cols]
    y = df_clean[target_col]

    split_idx = int(len(X) * (1 - test_size))
    X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
    y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]

    scaler = StandardScaler()
    numeric_cols = X_train.select_dtypes(include=[np.number]).columns
    X_train_scaled = X_train.copy()
    X_test_scaled = X_test.copy()
    X_train_scaled[numeric_cols] = scaler.fit_transform(X_train[numeric_cols])
    X_test_scaled[numeric_cols] = scaler.transform(X_test[numeric_cols])

    return X_train_scaled, X_test_scaled, y_train, y_test, feature_cols, scaler
