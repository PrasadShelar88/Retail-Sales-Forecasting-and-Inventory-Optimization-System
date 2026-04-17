from __future__ import annotations

from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import OUTPUTS_DIR
from .data_utils import generate_synthetic_retail_data, load_dataset
from .forecasting import iterative_forecast
from .inventory import inventory_policy
from .model_utils import train_forecasting_model
from .schemas import ForecastRequest, GenerateDataRequest, ReplenishmentRequest, TrainResponse

app = FastAPI(
    title="Retail Sales Forecasting & Inventory Optimization API",
    version="1.0.0",
    description="Synthetic retail demand forecasting and inventory optimization backend.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if Path(OUTPUTS_DIR).exists():
    app.mount("/outputs", StaticFiles(directory=str(OUTPUTS_DIR)), name="outputs")


@app.get("/")
def root():
    return {
        "message": "Retail Sales Forecasting & Inventory Optimization API",
        "docs": "/docs",
        "steps": [
            "POST /generate-data",
            "POST /train",
            "POST /forecast",
            "POST /replenishment",
        ],
    }


@app.get("/health")
def health():
    df = load_dataset()
    return {
        "status": "ok",
        "rows": int(len(df)),
        "stores": int(df["store_id"].nunique()),
        "items": int(df["item_id"].nunique()),
    }


@app.post("/generate-data")
def generate_data(payload: GenerateDataRequest):
    df = generate_synthetic_retail_data(payload.stores, payload.items, payload.days)
    return {
        "message": "Synthetic retail dataset generated successfully.",
        "rows": int(len(df)),
        "stores": int(df["store_id"].nunique()),
        "items": int(df["item_id"].nunique()),
    }


@app.post("/train", response_model=TrainResponse)
def train():
    df = load_dataset()
    metrics = train_forecasting_model(df)
    return TrainResponse(message="Model trained successfully.", **metrics)


@app.get("/catalog")
def catalog():
    df = load_dataset()
    sample = (
        df.groupby(["store_id", "item_id", "category"], as_index=False)
        .agg(avg_daily_sales=("qty_sold", "mean"), city=("city", "first"), lead_time_days=("lead_time_days", "first"))
        .sort_values(["store_id", "item_id"])
    )
    return {"records": sample.to_dict(orient="records")}


@app.post("/forecast")
def forecast(payload: ForecastRequest):
    df = load_dataset()
    try:
        result = iterative_forecast(df, payload.store_id, payload.item_id, payload.horizon_days)
        return result
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/replenishment")
def replenishment(payload: ReplenishmentRequest):
    df = load_dataset()
    try:
        forecast_bundle = iterative_forecast(df, payload.store_id, payload.item_id, max(payload.lead_time_days, 14))
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    forecast_values = [float(item["predicted_qty"]) for item in forecast_bundle["forecast"]]
    policy = inventory_policy(
        forecast_values=forecast_values,
        residual_std=forecast_bundle["residual_std"],
        on_hand=payload.on_hand,
        lead_time_days=payload.lead_time_days,
        service_level=payload.service_level,
        annual_demand=forecast_bundle["annual_demand"],
        ordering_cost=payload.ordering_cost,
        unit_cost=payload.unit_cost,
        holding_rate=payload.holding_rate,
    )

    return {
        "store_id": payload.store_id,
        "item_id": payload.item_id,
        "on_hand": payload.on_hand,
        "service_level": payload.service_level,
        "forecast": forecast_bundle["forecast"],
        "policy": policy,
    }


@app.get("/dashboard-summary")
def dashboard_summary():
    df = load_dataset()
    total_sales = float(df["qty_sold"].sum())
    avg_daily_sales = float(df.groupby("date")["qty_sold"].sum().mean())
    stockout_days = int(df["stockout_flag"].sum())
    by_category = df.groupby("category", as_index=False)["qty_sold"].sum().to_dict(orient="records")
    by_store = df.groupby("store_id", as_index=False)["qty_sold"].sum().to_dict(orient="records")
    top_items = (
        df.groupby(["item_id", "category"], as_index=False)["qty_sold"].sum()
        .sort_values("qty_sold", ascending=False)
        .head(10)
        .to_dict(orient="records")
    )
    trend = (
        df.groupby("date", as_index=False)["qty_sold"].sum().tail(60)
        .assign(date=lambda x: x["date"].astype(str))
        .to_dict(orient="records")
    )
    return {
        "total_sales": round(total_sales, 2),
        "avg_daily_sales": round(avg_daily_sales, 2),
        "stockout_days": stockout_days,
        "by_category": by_category,
        "by_store": by_store,
        "top_items": top_items,
        "trend": trend,
        "plot_url": "/outputs/forecast_plot.png",
    }


@app.get("/history/{store_id}/{item_id}")
def history(store_id: str, item_id: str):
    df = load_dataset()
    subset = df[(df["store_id"] == store_id) & (df["item_id"] == item_id)].sort_values("date")
    if subset.empty:
        raise HTTPException(status_code=404, detail="Series not found")
    subset = subset.tail(90).copy()
    subset["date"] = subset["date"].astype(str)
    return {"records": subset.to_dict(orient="records")}
