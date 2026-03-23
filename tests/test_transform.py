import pandas as pd
import pytest
from etl.transform import transform_all


# ─── Fixtures ─────────────────────────────────────────────────

@pytest.fixture
def base_sources():
    customers = pd.DataFrame({
        "customer_id": [f"CUST-{i:04d}" for i in range(1, 6)],
        "name":        ["Alice", "Bob", "Charlie", "Diana", "Eve"],
        "email":       [f"user{i}@test.com" for i in range(1, 6)],
        "country":     ["FR", "US", "FR", "DE", "FR"],
        "acquisition_channel": ["organic", "email", "social_media", "referral", "paid_search"],
        "created_at":  ["2022-01-01", "2022-03-15", "2023-06-10", "2023-09-01", "2024-01-20"],
    })

    products = pd.DataFrame({
        "product_id":    [f"PROD-{i:03d}" for i in range(1, 6)],
        "name":          ["Laptop", "Phone", "Shirt", "Apple", "Dumbbell"],
        "category":      ["Electronics", "electronics", "CLOTHING", "food", "Sports"],
        "vendor_id":     [f"vendor_{i:03d}" for i in range(1, 6)],
        "base_price_eur": [999.0, 499.0, None, 1.5, 29.99],
    })

    legacy_orders = pd.DataFrame({
        "order_id":   ["ORD-001", "ORD-002", "ORD-002", "ORD-003", "ORD-004"],  # ORD-002 duplicate
        "customer_id": ["CUST-0001", "CUST-0002", "CUST-0002", "CUST-0003", "CUST-0004"],
        "product_id":  ["PROD-001", "PROD-002", "PROD-002", "PROD-003", "PROD-004"],
        "order_date":  ["2023-01-15", "2023-02-20", "2023-02-20", "20230315", "14/04-2023"],
        "quantity":    [1, 2, 2, 1, 3],
        "amount": [999.0, 998.0, 998.0, 29.99, -50.0],  # -50 negative amount
        "currency":    ["EUR", "EUR", "EUR", "EUR", "EUR"],
        "status":      ["completed", "completed", "completed", "cancelled", "completed"],
    })

    api_orders = pd.DataFrame({
        "order_id":   ["ORD-005", "ORD-006", "ORD-007"],
        "customer_id": ["CUST-0001", None, "CUST-0005"],          # None → quarantine
        "product_id":  ["PROD-001", "PROD-002", None],            # None → quarantine
        "order_date":  ["2024-03-10", "2024-04-01", "2024-05-20"],
        "quantity":    [1, 1, 2],
        "amount": [1099.0, 549.0, 60.0],
        "currency":    ["USD", "EUR", "EUR"],
        "status":      ["completed", "pending", "completed"],
    })

    return {
        "customers":     customers,
        "products":      products,
        "legacy_orders": legacy_orders,
        "api_orders":    api_orders,
    }


# ─── Tests transform_all ──────────────────────────────────────

def test_output_keys(base_sources):
    result = transform_all(base_sources)
    assert set(result.keys()) == {"customers", "products", "orders", "quarantine"}


def test_deduplication(base_sources):
    result = transform_all(base_sources)
    orders = result["orders"]
    assert orders["order_id"].duplicated().sum() == 0, "Duplicates detected in fact_orders"


def test_negative_amounts_flagged(base_sources):
    result = transform_all(base_sources)
    orders = result["orders"]
    # ORD-004 has a negative amount → should be present but flagged
    neg = orders[orders["order_id"] == "ORD-004"]
    assert len(neg) == 1
    assert neg.iloc[0]["is_negative_amount"] is True or neg.iloc[0]["is_negative_amount"] == True


def test_quarantine_missing_ids(base_sources):
    result = transform_all(base_sources)
    q = result["quarantine"]
    # ORD-006 (customer_id None) and ORD-007 (product_id None) → quarantine
    assert "ORD-006" in q["order_id"].values
    assert "ORD-007" in q["order_id"].values


def test_usd_conversion(base_sources):
    result = transform_all(base_sources)
    orders = result["orders"]
    # ORD-005 : 1099 USD → should be converted to EUR (< 1099)
    row = orders[orders["order_id"] == "ORD-005"]
    assert len(row) == 1
    assert row.iloc[0]["total_eur"] < 1099.0, "Conversion USD→EUR not applied"


def test_category_normalization(base_sources):
    result = transform_all(base_sources)
    products = result["products"]
    categories = products["category"].unique()
    # No category should be in unnormalized lowercase or raw uppercase
    for cat in categories:
        assert cat == cat.strip()
        assert cat[0].isupper(), f"Category not normalized: {cat}"


def test_missing_price_imputed(base_sources):
    result = transform_all(base_sources)
    products = result["products"]
    assert products["base_price_eur"].isna().sum() == 0, "Missing prices not imputed"


def test_dates_parsed(base_sources):
    result = transform_all(base_sources)
    orders = result["orders"]
    assert pd.api.types.is_datetime64_any_dtype(orders["order_date"]), "order_date not parsed"
    assert orders["order_date"].isna().sum() == 0, "Unparsed dates present"


def test_orders_count(base_sources):
    result = transform_all(base_sources)
    total_input  = 5 + 3          # legacy(5 raw, 1 duplicate) + api(3)
    total_output = len(result["orders"]) + len(result["quarantine"])
    # All unique rows should be accounted for (8 - 1 duplicate = 7)
    assert total_output == 7