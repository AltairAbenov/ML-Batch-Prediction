import argparse

from sklearn.datasets import load_iris

from config import DB_PATH
from db import create_tables, get_connection


def main(reset: bool) -> None:
    if reset and DB_PATH.exists():
        DB_PATH.unlink()
        print(f"Old database {DB_PATH} removed")

    conn = get_connection()
    create_tables(conn)

    count = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
    if count > 0:
        print(f"input_data already has {count} rows, nothing loaded (use --reset to start over)")
        conn.close()
        return

    iris = load_iris()
    rows = [tuple(float(v) for v in row) for row in iris.data]
    conn.executemany(
        "INSERT INTO input_data (sepal_length, sepal_width, petal_length, petal_width) "
        "VALUES (?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    conn.close()
    print(f"Database {DB_PATH} created, {len(rows)} rows loaded into input_data")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create tables and load the Iris dataset")
    parser.add_argument("--reset", action="store_true", help="delete the existing database first")
    main(parser.parse_args().reset)
