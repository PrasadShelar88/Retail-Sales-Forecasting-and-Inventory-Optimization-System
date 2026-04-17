from __future__ import annotations

import pandas as pd


def make_features(group: pd.DataFrame) -> pd.DataFrame:
    group = group.sort_values("date").copy()
    for lag in [1, 7, 14, 28]:
        group[f"lag_{lag}"] = group["qty_sold"].shift(lag)
    for window in [7, 14, 28]:
        group[f"rolling_mean_{window}"] = group["qty_sold"].shift(1).rolling(window).mean()
        group[f"rolling_std_{window}"] = group["qty_sold"].shift(1).rolling(window).std()
    group["day_of_week"] = group["date"].dt.dayofweek
    group["week_of_year"] = group["date"].dt.isocalendar().week.astype(int)
    group["month"] = group["date"].dt.month
    group["quarter"] = group["date"].dt.quarter
    return group


def prepare_modeling_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df[df["stockout_flag"] == 0].copy()
    enriched = df.groupby(["store_id", "item_id"], group_keys=False).apply(make_features, include_groups=False)
    enriched = enriched.dropna().reset_index()
    return enriched


def get_feature_columns() -> list[str]:
    return [
        "lag_1",
        "lag_7",
        "lag_14",
        "lag_28",
        "rolling_mean_7",
        "rolling_mean_14",
        "rolling_mean_28",
        "rolling_std_7",
        "rolling_std_14",
        "rolling_std_28",
        "day_of_week",
        "week_of_year",
        "month",
        "quarter",
        "discount_pct",
        "on_promo",
        "price",
        "stock_on_hand",
        "lead_time_days",
        "unit_cost",
        "footfall_index",
    ]
