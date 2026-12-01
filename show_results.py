import argparse

from db import create_tables, get_connection


def main(limit: int) -> None:
    conn = get_connection()
    create_tables(conn)

    total = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
    done = conn.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
    print(f"input_data: {total} rows | predictions: {done} rows | waiting: {total - done}\n")

    print("Predictions by class:")
    for name, count in conn.execute(
        "SELECT prediction, COUNT(*) FROM predictions GROUP BY prediction ORDER BY prediction"
    ):
        print(f"  {name:<12} {count}")

    print(f"\nLast {limit} predictions:")
    print(f"  {'id':>4}  {'sepal_l':>7} {'sepal_w':>7} {'petal_l':>7} {'petal_w':>7}  "
          f"{'prediction':<12} timestamp")
    rows = conn.execute(
        """
        SELECT i.id, i.sepal_length, i.sepal_width, i.petal_length, i.petal_width,
               p.prediction, p.prediction_timestamp
        FROM predictions AS p
        JOIN input_data AS i ON i.id = p.id
        ORDER BY p.id DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    for r in rows:
        print(f"  {r[0]:>4}  {r[1]:>7} {r[2]:>7} {r[3]:>7} {r[4]:>7}  {r[5]:<12} {r[6]}")
    conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Show prediction results from the database")
    parser.add_argument("-n", type=int, default=10, help="how many latest predictions to show")
    main(parser.parse_args().n)
