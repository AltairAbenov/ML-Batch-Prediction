import logging
from datetime import datetime, timezone

import joblib
import numpy as np

from config import FEATURE_COLUMNS, LOG_PATH, MODEL_PATH
from db import create_tables, get_connection

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler(LOG_PATH, encoding="utf-8")],
)
logger = logging.getLogger("batch_predict")

SELECT_NEW_ROWS = f"""
SELECT i.id, {", ".join("i." + c for c in FEATURE_COLUMNS)}
FROM input_data AS i
LEFT JOIN predictions AS p ON p.id = i.id
WHERE p.id IS NULL
ORDER BY i.id
"""


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"{MODEL_PATH} not found. Run `python train.py` first.")
    return joblib.load(MODEL_PATH)


def run_batch() -> int:
    start = datetime.now(timezone.utc)
    logger.info("Batch started")

    conn = get_connection()
    try:
        create_tables(conn)

        rows = conn.execute(SELECT_NEW_ROWS).fetchall()
        if not rows:
            logger.info("No new rows to predict")
            return 0
        logger.info("Read %d new rows from input_data", len(rows))

        artifact = load_model()
        model, target_names = artifact["model"], artifact["target_names"]

        ids = [row[0] for row in rows]
        X = np.array([row[1:] for row in rows], dtype=float)
        predicted = model.predict(X)

        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        results = [(i, target_names[int(p)], timestamp) for i, p in zip(ids, predicted)]

        conn.executemany(
            "INSERT INTO predictions (id, prediction, prediction_timestamp) VALUES (?, ?, ?)",
            results,
        )
        conn.commit()
    except Exception:
        conn.rollback()
        logger.exception("Batch failed")
        raise
    finally:
        conn.close()

    seconds = (datetime.now(timezone.utc) - start).total_seconds()
    logger.info("Wrote %d predictions (ids %d-%d) in %.2f s", len(results), ids[0], ids[-1], seconds)
    return len(results)


if __name__ == "__main__":
    run_batch()
