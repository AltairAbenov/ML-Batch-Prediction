import argparse
import random

from sklearn.datasets import load_iris

from db import create_tables, get_connection


def generate_rows(n: int) -> list[tuple[float, float, float, float]]:
    iris = load_iris()
    rows = []
    for _ in range(n):
        base = random.choice(iris.data)
        row = tuple(round(max(0.1, float(v) + random.uniform(-0.2, 0.2)), 1) for v in base)
        rows.append(row)
    return rows


def add_rows(n: int) -> int:
    conn = get_connection()
    create_tables(conn)
    rows = generate_rows(n)
    conn.executemany(
        "INSERT INTO input_data (sepal_length, sepal_width, petal_length, petal_width) "
        "VALUES (?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    conn.close()
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate new data arriving in input_data")
    parser.add_argument("-n", type=int, default=10, help="number of new rows (default 10)")
    added = add_rows(parser.parse_args().n)
    print(f"{added} new rows added to input_data")
