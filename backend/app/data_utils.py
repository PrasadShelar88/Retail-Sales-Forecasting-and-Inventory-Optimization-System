from __future__ import annotations

import math
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from .config import DATA_FILE


def generate_synthetic_retail_data(stores: int = 4, items: int = 8, days: int = 365, seed: int = 42) -> pd.DataFrame:
    """Generate a realistic beginner-friendly synthetic retail dataset."""
    rng = np.random.default_rng(seed)
    start_date = datetime.today().date() - timedelta(days=days - 1)
    dates = pd.date_range(start=start_date, periods=days, freq="D")

    categories = ["Grocery", "Beverages", "Personal Care", "Household"]
    cities = ["Pune", "Mumbai", "Nagpur", "Nashik", "Chhatrapati Sambhajinagar", "Thane"]

    rows = []
    for s in range(1, stores + 1):
        store_id = f"S{s:03d}"
        city = cities[(s - 1) % len(cities)]
        footfall_index = 0.9 + 0.15 * s

        for i in range(1, items + 1):
            item_id = f"I{i:03d}"
            category = categories[(i - 1) % len(categories)]
            base_demand = 18 + i * 2 + s
            unit_cost = 40 + i * 8
            price = unit_cost * (1.3 + 0.1 * ((i - 1) % 3))
            lead_time_days = int(3 + (i % 5) + (s % 2))
            shelf_life_days = 30 if category == "Grocery" else 180

            for d_idx, date in enumerate(dates):
                dow = date.dayofweek
                month = date.month
                weekend_boost = 1.18 if dow in [5, 6] else 1.0
                festival_boost = 1.30 if month in [10, 11, 12] else 1.0
                summer_boost = 1.20 if category == "Beverages" and month in [3, 4, 5, 6] else 1.0
                promo_flag = 1 if rng.random() < 0.12 else 0
                discount_pct = rng.choice([0, 5, 10, 15, 20], p=[0.88, 0.03, 0.04, 0.03, 0.02])
                if promo_flag == 0:
                    discount_pct = 0
                promo_boost = 1 + (discount_pct / 100.0) * 1.6
                trend = 1 + 0.0009 * d_idx
                seasonality = 1 + 0.12 * math.sin(2 * math.pi * d_idx / 7)
                noise = max(0.65, rng.normal(1.0, 0.12))

                expected_demand = base_demand * footfall_index * weekend_boost * festival_boost * summer_boost * promo_boost * trend * seasonality * noise
                qty_sold = max(0, int(round(expected_demand + rng.normal(0, 2.5))))

                stock_on_hand = max(30, int(base_demand * lead_time_days * rng.uniform(1.4, 2.4)))
                stockout_flag = 1 if qty_sold > stock_on_hand else 0
                if stockout_flag:
                    qty_sold = stock_on_hand

                rows.append(
                    {
                        "date": date,
                        "store_id": store_id,
                        "item_id": item_id,
                        "category": category,
                        "city": city,
                        "price": round(price * (1 - discount_pct / 100.0), 2),
                        "base_price": round(price, 2),
                        "discount_pct": discount_pct,
                        "on_promo": promo_flag,
                        "qty_sold": qty_sold,
                        "stock_on_hand": stock_on_hand,
                        "stockout_flag": stockout_flag,
                        "lead_time_days": lead_time_days,
                        "unit_cost": round(unit_cost, 2),
                        "holding_cost_rate": 0.20,
                        "ordering_cost": 300.0,
                        "footfall_index": round(footfall_index, 2),
                        "shelf_life_days": shelf_life_days,
                    }
                )

    df = pd.DataFrame(rows)
    df.to_csv(DATA_FILE, index=False)
    return df


def load_dataset() -> pd.DataFrame:
    if not Path(DATA_FILE).exists():
        return generate_synthetic_retail_data()
    return pd.read_csv(DATA_FILE, parse_dates=["date"])
