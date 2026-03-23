import pandas as pd
import json
from pathlib import Path

RAW = Path("data/raw")

def extract_customers() -> pd.DataFrame:
    return pd.read_csv(RAW / "customers.csv")

def extract_products() -> pd.DataFrame:
    return pd.read_csv(RAW / "products_catalog.csv")

def extract_legacy_orders() -> pd.DataFrame:
    return pd.read_csv(RAW / "orders_legacy.csv", dtype={"order_date": str})

def extract_api_orders() -> pd.DataFrame:
    with open(RAW / "orders_api.json", encoding="utf-8") as f:
        records = json.load(f)
    return pd.DataFrame(records)

def extract_all() -> dict[str, pd.DataFrame]:
    return {
        "customers":     extract_customers(),
        "products":      extract_products(),
        "legacy_orders": extract_legacy_orders(),
        "api_orders":    extract_api_orders(),
    }


if __name__ == "__main__":
    sources = extract_all()
    for name, df in sources.items():
        print(f"\n {name} — {len(df)} lignes, {df.shape[1]} colonnes")
        print(df.head(3).to_string())