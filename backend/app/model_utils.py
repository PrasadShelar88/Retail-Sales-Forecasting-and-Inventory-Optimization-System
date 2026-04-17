from __future__ import annotations

import json
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import GroupShuffleSplit

from .config import METRICS_FILE, MODEL_FILE, PLOT_FILE
from .features import get_feature_columns, prepare_modeling_data


def train_forecasting_model(df: pd.DataFrame):
    model_df = prepare_modeling_data(df)
    features = get_feature_columns()

    X = model_df[features]
    y = model_df["qty_sold"]
    groups = model_df["store_id"].astype(str) + "_" + model_df["item_id"].astype(str)

    splitter = GroupShuffleSplit(test_size=0.2, random_state=42, n_splits=1)
    train_idx, test_idx = next(splitter.split(X, y, groups))
    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

    model = RandomForestRegressor(
        n_estimators=220,
        max_depth=16,
        min_samples_split=4,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mae = float(mean_absolute_error(y_test, preds))
    rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
    residual_std = float(np.std(y_test - preds))

    artifact = {
        "model": model,
        "features": features,
        "residual_std": residual_std,
    }
    joblib.dump(artifact, MODEL_FILE)

    metrics = {
        "mae": mae,
        "rmse": rmse,
        "rows_used": int(len(model_df)),
        "features": features,
        "residual_std": residual_std,
    }
    METRICS_FILE.write_text(json.dumps(metrics, indent=2))

    _save_diagnostic_plot(y_test.reset_index(drop=True), pd.Series(preds), PLOT_FILE)
    return metrics


def load_model_artifact():
    if not Path(MODEL_FILE).exists():
        raise FileNotFoundError("Model not trained yet. Call /train first.")
    return joblib.load(MODEL_FILE)


def _save_diagnostic_plot(actual: pd.Series, predicted: pd.Series, path: Path):
    plt.figure(figsize=(10, 5))
    sample = min(80, len(actual))
    plt.plot(actual.iloc[:sample].values, label="Actual")
    plt.plot(predicted.iloc[:sample].values, label="Predicted")
    plt.title("Actual vs Predicted Sales")
    plt.xlabel("Sample Index")
    plt.ylabel("Qty Sold")
    plt.legend()
    plt.tight_layout()
    plt.savefig(path)
    plt.close()
