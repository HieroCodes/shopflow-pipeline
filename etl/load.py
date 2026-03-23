import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

def get_engine():
    url = (
        f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
        f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    )
    return create_engine(url)


def load_all(data: dict[str, pd.DataFrame]) -> None:
    engine = get_engine()

    TABLE_MAP = {
        "customers":  "dim_customers",
        "products":   "dim_products",
        "orders":     "fact_orders",
        "quarantine": "quarantine_orders",
    }

    with engine.begin() as conn:
        for key, table in TABLE_MAP.items():
            df = data[key]
            df.to_sql(table, conn, if_exists="replace", index=False)
            print(f"{table} — {len(df)} rows loaded")


if __name__ == "__main__":
    from etl.extract import extract_all
    from etl.transform import transform_all

    sources = extract_all()
    data    = transform_all(sources)
    load_all(data)

    # Quick verification
    engine = get_engine()
    with engine.connect() as conn:
        for table in ["dim_customers", "dim_products", "fact_orders", "quarantine_orders"]:
            count = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
            print(f"📊 {table} → {count} rows in database")