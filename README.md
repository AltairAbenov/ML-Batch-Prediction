# Batch Prediction Pipeline (Practical Task 7)

A batch prediction pipeline that simulates a real-world ML system:

1. reads input data from a database,
2. runs a trained ML model on it,
3. stores the predictions back into the database,
4. runs automatically on a schedule.

The model is the Iris classifier from Practical Task 6 (Random Forest, 50 trees, max depth 3).
The database is **SQLite** (`iris.db`), built into Python, no server needed.

```
 input_data ──► batch_predict.py ──► predictions
  (SQLite)       loads model.joblib     (SQLite)
                       ▲
             scheduler.py (every 5 min) / cron
```

## Project structure

```
├── config.py          # paths, feature columns, schedule interval
├── db.py              # connection + table schema
├── train.py           # trains the model and saves model.joblib
├── init_db.py         # creates tables and loads the Iris dataset into input_data
├── add_data.py        # simulates new data arriving (random rows)
├── batch_predict.py   # the batch job: read -> predict -> write
├── scheduler.py       # runs the batch job every N minutes (Python scheduler)
├── show_results.py    # prints table counts and the latest predictions
├── requirements.txt
└── README.md
```

## Database schema

**input_data**

| column | type |
|---|---|
| id | INTEGER PRIMARY KEY AUTOINCREMENT |
| sepal_length | REAL |
| sepal_width | REAL |
| petal_length | REAL |
| petal_width | REAL |

**predictions**

| column | type |
|---|---|
| id | INTEGER PRIMARY KEY, references `input_data.id` |
| prediction | TEXT (`setosa`, `versicolor`, `virginica`) |
| prediction_timestamp | TEXT, ISO 8601 in UTC |

`predictions.id` is the same id as the row in `input_data`, so every input row has at most one prediction.

## How the batch job works

`batch_predict.py`:

1. connects to the database;
2. reads only rows **without a prediction yet**:
   ```sql
   SELECT i.* FROM input_data i
   LEFT JOIN predictions p ON p.id = i.id
   WHERE p.id IS NULL
   ```
3. loads the trained model from `model.joblib`;
4. predicts all rows at once (one batch);
5. writes `(id, prediction, prediction_timestamp)` into `predictions` in one transaction;
6. logs the result to the console and `batch_predict.log`.

Running it again does nothing if there is no new data, so rows are never predicted twice.
If a run fails, the transaction is rolled back and the rows are picked up by the next run.

## Setup

```bash
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

python train.py                  # creates model.joblib
python init_db.py                # creates iris.db and loads 150 Iris rows
```

## Run once (manually)

```bash
python batch_predict.py
python show_results.py
```

Simulate new data and run again:

```bash
python add_data.py -n 10
python batch_predict.py          # predicts only the 10 new rows
```

## Run on a schedule

### Option 1 – Python scheduler (works on Windows, macOS, Linux)

```bash
python scheduler.py                          # every 5 minutes
python scheduler.py --minutes 10             # every 10 minutes
python scheduler.py --minutes 5 --simulate 5 # add 5 random rows before each run (demo)
```

The job runs once immediately, then every N minutes. Stop with `Ctrl+C`.
The interval can also be set with the `SCHEDULE_MINUTES` environment variable.

### Option 2 – cron (Linux / macOS)

`crontab -e` and add:

```
*/5 * * * * /full/path/to/venv/bin/python /full/path/to/ml-batch-prediction/batch_predict.py >> /full/path/to/ml-batch-prediction/cron.log 2>&1
```

`*/5 * * * *` = every 5 minutes. All paths in the project are absolute (`config.py`),
so cron can start the script from any working directory.

### Option 3 – Windows Task Scheduler

```bat
schtasks /create /tn "IrisBatchPrediction" /sc minute /mo 5 ^
  /tr "C:\full\path\to\venv\Scripts\python.exe C:\full\path\to\ml-batch-prediction\batch_predict.py"
```

Remove it with `schtasks /delete /tn "IrisBatchPrediction" /f`.

## Example output

```
2026-12-01 15:16:34 [INFO] Batch started
2026-12-01 15:16:34 [INFO] Read 150 new rows from input_data
2026-12-01 15:16:35 [INFO] Wrote 150 predictions (ids 1-150) in 1.05 s
2026-12-01 15:16:35 [INFO] Batch started
2026-12-01 15:16:35 [INFO] No new rows to predict
```

Accuracy of the stored predictions on the 150 original Iris rows: **0.98**.
