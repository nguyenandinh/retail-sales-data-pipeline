import os
from pathlib import Path
import subprocess
import sys
import pandas as pd
import pytest
import psycopg

ROOT = Path(__file__).resolve().parents[1]

@pytest.fixture(scope="module")
def output():
    subprocess.run([sys.executable, "run_pipeline.py", "--skip-load"], cwd=ROOT, check=True)
    return pd.read_parquet(ROOT / "data/processed/orders")

def test_local_pipeline(output):
    assert len(output) == 5
    assert output.order_id.is_unique
    assert output.total_amount.sum() == 118500000
    assert output.groupby("region").total_amount.sum().to_dict() == {
        "Central": 12000000, "North": 50000000, "South": 56500000}

@pytest.mark.skipif(os.getenv("RUN_POSTGRES_TESTS") != "1", reason="Requires disposable PostgreSQL")
def test_postgres_rerun(output):
    conn_params = {k: os.environ["DB_" + v] for k,v in
                   {"host":"HOST","port":"PORT","dbname":"NAME","user":"USER","password":"PASSWORD"}.items()}
    for _ in range(2):
        subprocess.run([sys.executable, "src/load.py"], cwd=ROOT, check=True)
    with psycopg.connect(**conn_params) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT count(*), count(DISTINCT order_id), sum(total_amount) FROM orders")
            assert cur.fetchone() == (5, 5, 118500000)
            for statement in (ROOT/"sql/analytics.sql").read_text().split(";"):
                if statement.strip():
                    cur.execute(statement)
                    assert cur.fetchall()
