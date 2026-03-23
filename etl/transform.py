import pandas as pd
import numpy as np
from pathlib import Path

PROCESSED = Path("data/processed")
PROCESSED.mkdir(parents=True, exist_ok=True)

USD_TO_EUR = 0.92

CATEGORY_MAP = {
    "electronics": "Electronics",
    "elec":        "Electronics",
    "clothing":    "Clothing",
    "cloth":       "Clothing",
    "home":        "Home",
    "food":        "Food",
    "sports":      "Sports",
    "sport":       "Sports",
}

# ─── Products ────────────────────────────────────────────────
def transform_products(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Normalize categories
    df["category"] = (
        df["category"]
        .str.strip()
        .str.lower()
        .map(CATEGORY_MAP)
        .fillna("Other")
    )

    # Null prices → median by category
    median_by_cat = df.groupby("category")["base_price_eur"].transform("median")
    global_median = df["base_price_eur"].median()
    df["base_price_eur"] = df["base_price_eur"].fillna(median_by_cat).fillna(global_median)

    return df


# ─── Customers ────────────────────────────────────────────────
def transform_customers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    return df


# ─── Parsing dates multi-format ───────────────────────────────
def _parse_date(val: str) -> pd.Timestamp | None:
    if pd.isna(val):
        return None

    val = str(val).strip()
    formats = [
        "%Y-%m-%d",   # 2024-05-14  ← format correct
        "%Y%d%m",     # 20241405
        "%d/%m-%Y",   # 14/05-2023
        "%m.%d.%Y",   # 05.14.2023
        "%d-%m-%Y",
        "%Y%m%d",
    ]
    for fmt in formats:
        try:
            return pd.to_datetime(val, format=fmt)
        except ValueError:
            continue
    return None  # irrecoverable → will be quarantined


# ─── Unified Orders ───────────────────────────────────────────
def _clean_orders(df: pd.DataFrame, source: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = df.copy()
    df["source"] = source

    # Deduplication
    df = df.drop_duplicates(subset=["order_id"])

    # Parsing date
    df["order_date"] = df["order_date"].apply(_parse_date)

    # Conversion USD → EUR
    usd_mask = df["currency"] == "USD"
    df.loc[usd_mask, "amount"] = df.loc[usd_mask, "amount"] * USD_TO_EUR
    df["currency"] = "EUR"

    # Quarantine : irrecoverable rows
    quarantine_mask = (
        df["customer_id"].isna() |
        df["product_id"].isna() |
        df["amount"].isna() |
        df["order_date"].isna()
    )
    quarantine = df[quarantine_mask].copy()
    if len(quarantine) > 0:
        quarantine["reason"] = (
            quarantine[["customer_id", "product_id", "amount", "order_date"]]
            .isna()
            .apply(lambda r: ", ".join(r.index[r].tolist()), axis=1)
            .values
        )
    else:
        quarantine["reason"] = pd.Series(dtype=str)
    clean = df[~quarantine_mask].copy()

    # Negative amounts → excluded from revenue but retained (flag)
    clean["is_negative_amount"] = clean["amount"] < 0

    return clean, quarantine


def transform_orders(legacy: pd.DataFrame, api: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    clean_legacy, quar_legacy = _clean_orders(legacy, "legacy_csv")
    clean_api,    quar_api    = _clean_orders(api,    "api_json")

    orders    = pd.concat([clean_legacy, clean_api], ignore_index=True)
    quarantine = pd.concat([quar_legacy, quar_api],  ignore_index=True)

    # Calculate total_eur
    orders["total_eur"] = orders["amount"] * orders["quantity"]

    # Final types
    orders["order_date"] = pd.to_datetime(orders["order_date"])
    orders["quantity"]   = orders["quantity"].astype(int)

    return orders, quarantine


# ─── Complete transform pipeline ───────────────────────────────
def transform_all(sources: dict) -> dict[str, pd.DataFrame]:
    customers = transform_customers(sources["customers"])
    products  = transform_products(sources["products"])
    orders, quarantine = transform_orders(sources["legacy_orders"], sources["api_orders"])

    # Save processed
    customers.to_csv(PROCESSED / "customers_clean.csv",   index=False)
    products.to_csv(PROCESSED  / "products_clean.csv",    index=False)
    orders.to_csv(PROCESSED    / "orders_clean.csv",      index=False)
    quarantine.to_csv(PROCESSED / "orders_quarantine.csv", index=False)

    return {
        "customers":  customers,
        "products":   products,
        "orders":     orders,
        "quarantine": quarantine,
    }


if __name__ == "__main__":
    from etl.extract import extract_all

    sources = extract_all()
    result  = transform_all(sources)

    for name, df in result.items():
        print(f"\n {name} — {len(df)} lignes")
        print(df.head(3).to_string())

    print(f"\n  Quarantine : {len(result['quarantine'])} broken orders")
    print(result["quarantine"]["reason"].value_counts().to_string())