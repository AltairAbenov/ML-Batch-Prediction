import os
from pathlib import Path

BASE_DIR = Path(__file__).parent

DB_PATH = Path(os.getenv("DB_PATH", BASE_DIR / "iris.db"))
MODEL_PATH = Path(os.getenv("MODEL_PATH", BASE_DIR / "model.joblib"))
LOG_PATH = Path(os.getenv("LOG_PATH", BASE_DIR / "batch_predict.log"))

FEATURE_COLUMNS = ["sepal_length", "sepal_width", "petal_length", "petal_width"]

SCHEDULE_MINUTES = int(os.getenv("SCHEDULE_MINUTES", "5"))
