# Retail Forecasting Backend

FastAPI backend for a Retail Sales Forecasting & Inventory Optimization System.

## Features
- Synthetic retail dataset generation
- Model training with Random Forest
- Forecasting by store and item
- Inventory optimization using Safety Stock, Reorder Point, and EOQ
- Summary dashboard endpoints

## Run
```bash
python -m venv venv
venv\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend URL: http://127.0.0.1:8000
