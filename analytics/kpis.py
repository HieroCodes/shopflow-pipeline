import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
from pathlib import Path
import os

load_dotenv()

EXPORTS = Path("data/powerbi")
EXPORTS.mkdir(parents=True, exist_ok=True)

def get_engine():
    return create_engine(
        f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
        f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    )


def load_tables(engine) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    orders    = pd.read_sql("SELECT * FROM fact_orders",   engine)
    products  = pd.read_sql("SELECT * FROM dim_products",  engine)
    customers = pd.read_sql("SELECT * FROM dim_customers", engine)

    orders["order_date"] = pd.to_datetime(orders["order_date"])
    orders["year"]       = orders["order_date"].dt.year
    orders["month"]      = orders["order_date"].dt.to_period("M").astype(str)

    # Exclude refunds and cancellations (negative amounts)
    orders = orders[~orders["is_negative_amount"]]

    # Joining dimensions for easier KPI calculations
    orders = orders.merge(products[["product_id", "category", "vendor_id"]], on="product_id", how="left")
    orders = orders.merge(customers[["customer_id", "acquisition_channel"]], on="customer_id", how="left")

    return orders, products, customers


# ─── KPI 1 — Monthly Recurring Revenue (MRR) by Category ────────────────────
def kpi_mrr_by_category(orders: pd.DataFrame) -> pd.DataFrame:
    df = (
        orders[orders["status"] == "completed"]
        .groupby(["month", "category"])["total_eur"]
        .sum()
        .reset_index()
        .rename(columns={"total_eur": "revenue_eur"})
        .sort_values("month")
    )
    df.to_csv(EXPORTS / "kpi1_mrr_by_category.csv", index=False)
    return df


# ─── KPI 2 — Average Basket by Acquisition Channel ─────────────
def kpi_avg_basket_by_channel(orders: pd.DataFrame) -> pd.DataFrame:
    df = (
        orders[orders["status"] == "completed"]
        .groupby("acquisition_channel")["total_eur"]
        .mean()
        .reset_index()
        .rename(columns={"total_eur": "avg_basket_eur"})
        .round(2)
        .sort_values("avg_basket_eur", ascending=False)
    )
    df.to_csv(EXPORTS / "kpi2_avg_basket_by_channel.csv", index=False)
    return df


# ─── KPI 3 — Top 10 clients by LTV ──────────────────────────
def kpi_top10_ltv(orders: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    df = (
        orders[orders["status"] == "completed"]
        .groupby("customer_id")["total_eur"]
        .sum()
        .reset_index()
        .rename(columns={"total_eur": "ltv_eur"})
        .merge(customers[["customer_id", "acquisition_channel"]], on="customer_id", how="left")
        .sort_values("ltv_eur", ascending=False)
        .head(10)
        .round(2)
    )
    df.to_csv(EXPORTS / "kpi3_top10_ltv.csv", index=False)
    return df


# ─── KPI 4 — Cancellation Rate by Vendor ────────────────────
def kpi_cancellation_by_vendor(orders: pd.DataFrame) -> pd.DataFrame:
    total      = orders.groupby("vendor_id")["order_id"].count().rename("total_orders")
    cancelled  = (
        orders[orders["status"] == "cancelled"]
        .groupby("vendor_id")["order_id"]
        .count()
        .rename("cancelled_orders")
    )
    df = pd.concat([total, cancelled], axis=1).fillna(0).reset_index()
    df["cancellation_rate"] = (df["cancelled_orders"] / df["total_orders"] * 100).round(2)
    df = df.sort_values("cancellation_rate", ascending=False)
    df.to_csv(EXPORTS / "kpi4_cancellation_by_vendor.csv", index=False)
    return df


# ─── KPI 5 — Monthly Churn ─────────────────────────
def kpi_monthly_churn(orders: pd.DataFrame) -> pd.DataFrame:
    completed = orders[orders["status"] == "completed"][["customer_id", "month"]]

    months = sorted(completed["month"].unique())
    rows = []

    for i in range(1, len(months)):
        prev = set(completed[completed["month"] == months[i-1]]["customer_id"])
        curr = set(completed[completed["month"] == months[i]]["customer_id"])
        churned = len(prev - curr)
        churn_rate = round(churned / len(prev) * 100, 2) if prev else 0
        rows.append({
            "month":       months[i],
            "active_prev": len(prev),
            "active_curr": len(curr),
            "churned":     churned,
            "churn_rate":  churn_rate,
        })

    df = pd.DataFrame(rows)
    df.to_csv(EXPORTS / "kpi5_monthly_churn.csv", index=False)
    return df


# ─── KPI 6 — YoY Revenue ──────────────────────────────────────────
def kpi_yoy_revenue(orders: pd.DataFrame) -> pd.DataFrame:
    df = (
        orders[orders["status"] == "completed"]
        .groupby("year")["total_eur"]
        .sum()
        .reset_index()
        .rename(columns={"total_eur": "revenue_eur"})
        .round(2)
    )
    df["yoy_growth"] = df["revenue_eur"].pct_change().mul(100).round(2)
    df["year"] = df["year"].astype(str)
    df.to_csv(EXPORTS / "kpi6_yoy_revenue.csv", index=False)
    return df


# ─── Runner ───────────────────────────────────────────────────
def run_all():
    engine = get_engine()
    orders, products, customers = load_tables(engine)

    kpis = {
        "KPI 1 — MRR by Category":         kpi_mrr_by_category(orders),
        "KPI 2 — Average Basket by Channel":     kpi_avg_basket_by_channel(orders),
        "KPI 3 — Top 10 LTV":                kpi_top10_ltv(orders, customers),
        "KPI 4 — Cancellation Rate by Vendor":    kpi_cancellation_by_vendor(orders),
        "KPI 5 — Monthly Churn":             kpi_monthly_churn(orders),
        "KPI 6 — YoY Revenue":               kpi_yoy_revenue(orders),
    }

    for name, df in kpis.items():
        print(f"\n📊 {name}")
        print(df.head(5).to_string(index=False))

    print(f"\n6 CSV exports ready in data/powerbi/")


if __name__ == "__main__":
    run_all()