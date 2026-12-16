import os
import pandas as pd
import psycopg
from dotenv import load_dotenv

load_dotenv()


def load_data(parquet_path):

    # 1) Read processed Parquet data
    df = pd.read_parquet(parquet_path)

    # Convert order_date to python date
    df["order_date"] = pd.to_datetime(df["order_date"]).dt.date

    print("Record to load:", len(df))

    # 2) Connect to PostgreSQL
    conn = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    # Initialize the table if necessary (idempotent DDL).
    from pathlib import Path
    with conn.cursor() as cursor:
        cursor.execute((Path(__file__).resolve().parents[1] / "sql/schema.sql").read_text())

    # 3) Define INSERT query
    insert_query = """
        INSERT INTO orders (
            order_id,
            order_date,
            customer_id,
            product_id,
            category,
            quantity,
            unit_price,
            region,
            total_amount
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (order_id) DO NOTHING;
    """

    # 4) Insert records
    inserted_count = 0 
    
    with conn.cursor() as cursor:
        for row in df.itertuples(index=False):
            cursor.execute(
                insert_query,
                (
                    row.order_id,
                    row.order_date,
                    row.customer_id,
                    row.product_id,
                    row.category,
                    int(row.quantity),
                    int(row.unit_price),
                    row.region,
                    int(row.total_amount)
                )
            )

            inserted_count += cursor.rowcount

    # 5) Commit transaction
    conn.commit()
    processed_count = len(df)
    skipped_count = processed_count - inserted_count
    conn.close()

    print(f"Records processed: {processed_count}")
    print(f"Records inserted: {inserted_count}")
    print(f"Records skipped: {skipped_count}")

if __name__ == "__main__":
    load_data("data/processed/orders")