from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
OUTPUTS_DIR = BASE_DIR / "outputs"
DATA_FILE = DATA_DIR / "retail_sales_data.csv"
MODEL_FILE = MODELS_DIR / "forecast_model.pkl"
METRICS_FILE = OUTPUTS_DIR / "metrics.json"
PLOT_FILE = OUTPUTS_DIR / "forecast_plot.png"

for path in [DATA_DIR, MODELS_DIR, OUTPUTS_DIR]:
    path.mkdir(parents=True, exist_ok=True)
