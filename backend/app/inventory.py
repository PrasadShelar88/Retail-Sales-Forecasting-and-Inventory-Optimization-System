from __future__ import annotations

import math
from statistics import NormalDist


def inventory_policy(
    forecast_values: list[float],
    residual_std: float,
    on_hand: int,
    lead_time_days: int,
    service_level: float,
    annual_demand: float,
    ordering_cost: float,
    unit_cost: float,
    holding_rate: float,
) -> dict:
    z_score = NormalDist().inv_cdf(service_level)
    horizon = min(lead_time_days, len(forecast_values))
    mu_L = sum(forecast_values[:horizon])
    sigma_L = residual_std * math.sqrt(max(1, lead_time_days))
    safety_stock = z_score * sigma_L
    reorder_point = mu_L + safety_stock
    annual_holding_cost = unit_cost * holding_rate
    eoq = math.sqrt((2 * annual_demand * ordering_cost) / annual_holding_cost) if annual_holding_cost > 0 else mu_L
    order_qty = max(0.0, max(eoq, reorder_point - on_hand))

    return {
        "lead_time_demand": round(mu_L, 2),
        "lead_time_std": round(sigma_L, 2),
        "safety_stock": round(safety_stock, 2),
        "reorder_point": round(reorder_point, 2),
        "eoq": round(eoq, 2),
        "recommended_order_qty": round(order_qty, 2),
        "status": "Reorder Now" if on_hand <= reorder_point else "Stock Sufficient",
    }
