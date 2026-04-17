from __future__ import annotations

import copy
from datetime import timedelta

import numpy as np
import pandas as pd

from .features import get_feature_columns, make_features
from .model_utils import load_model_artifact


def _prepare_series(df: pd.DataFrame, store_id: str, item_id: str) -> pd.DataFrame:
    series_df = df[(df["store_id"] == store_id) & (df["item_id"] == item_id)].copy()
    if series_df.empty:
        raise ValueError(f"No data found for store_id={store_id}, item_id={item_id}")
    return series_df.sort_values("date").reset_index(drop=True)


def iterative_forecast(df: pd.DataFrame, store_id: str, item_id: str, horizon_days: int = 7) -> dict:
    artifact = load_model_artifact()
    model = artifact["model"]
    features = artifact["features"]
    residual_std = float(artifact.get("residual_std", 1.0))

    series_df = _prepare_series(df, store_id, item_id)
    working = series_df.copy()
    forecasts: list[dict] = []

    last_row = working.iloc[-1].to_dict()
    base_price = float(last_row["base_price"])
    unit_cost = float(last_row["unit_cost"])
    ordering_cost = float(last_row["ordering_cost"])
    holding_cost_rate = float(last_row["holding_cost_rate"])
    lead_time_days = int(last_row["lead_time_days"])

    for step in range(1, horizon_days + 1):
        next_date = pd.Timestamp(working["date"].max()) + timedelta(days=1)
        new_row = copy.deepcopy(last_row)
        new_row["date"] = next_date
        new_row["discount_pct"] = 0
        new_row["on_promo"] = 0
        new_row["price"] = base_price
        new_row["stockout_flag"] = 0
        new_row["stock_on_hand"] = max(int(working.iloc[-1]["stock_on_hand"]), 50)
        new_row["qty_sold"] = np.nan
        working = pd.concat([working, pd.DataFrame([new_row])], ignore_index=True)

        featured = make_features(working.copy())
        target_row = featured.iloc[-1]
        X_pred = pd.DataFrame([target_row[features]])
        prediction = float(max(0, model.predict(X_pred)[0]))
        working.loc[working.index[-1], "qty_sold"] = round(prediction)
        forecasts.append(
            {
                "date": str(next_date.date()),
                "predicted_qty": round(prediction, 2),
            }
        )

    annual_demand = float(max(1, series_df["qty_sold"].mean() * 365))

    return {
        "store_id": store_id,
        "item_id": item_id,
        "lead_time_days": lead_time_days,
        "unit_cost": unit_cost,
        "ordering_cost": ordering_cost,
        "holding_cost_rate": holding_cost_rate,
        "annual_demand": annual_demand,
        "residual_std": residual_std,
        "forecast": forecasts,
        "history_tail": series_df.tail(30).to_dict(orient="records"),
    }
