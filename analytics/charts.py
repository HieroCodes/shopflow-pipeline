import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from pathlib import Path

POWERBI  = Path("data/powerbi")
CHARTS   = Path("data/charts")
CHARTS.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor":   "white",
    "axes.grid":        True,
    "grid.alpha":       0.3,
    "font.size":        11,
})


def chart_mrr_by_category():
    df = pd.read_csv(POWERBI / "kpi1_mrr_by_category.csv")
    pivot = df.pivot(index="month", columns="category", values="revenue_eur").fillna(0)
    # Show only the last 12 months for better readability
    pivot = pivot.tail(12)

    ax = pivot.plot(kind="bar", stacked=True, figsize=(14, 6), colormap="tab10")
    ax.set_title("KPI 1 — Monthly Revenue by Category", fontsize=14, fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("Revenue (€)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}€"))
    ax.set_xticklabels(pivot.index, rotation=45, ha="right")
    ax.legend(loc="upper left", bbox_to_anchor=(1, 1))
    plt.tight_layout()
    plt.savefig(CHARTS / "kpi1_mrr_by_category.png", dpi=150)
    plt.close()
    print("kpi1_mrr_by_category.png")


def chart_avg_basket_by_channel():
    df = pd.read_csv(POWERBI / "kpi2_avg_basket_by_channel.csv")

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(df["acquisition_channel"], df["avg_basket_eur"], color="steelblue")
    ax.bar_label(bars, fmt="%.0f€", padding=5)
    ax.set_title("KPI 2 — Panier moyen par canal d'acquisition", fontsize=14, fontweight="bold")
    ax.set_xlabel("Panier moyen (€)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}€"))
    plt.tight_layout()
    plt.savefig(CHARTS / "kpi2_avg_basket_by_channel.png", dpi=150)
    plt.close()
    print("kpi2_avg_basket_by_channel.png")


def chart_top10_ltv():
    df = pd.read_csv(POWERBI / "kpi3_top10_ltv.csv")

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.RdYlGn([i / len(df) for i in range(len(df))])
    bars = ax.barh(df["customer_id"], df["ltv_eur"], color=colors)
    ax.bar_label(bars, fmt="%.0f€", padding=5)
    ax.set_title("KPI 3 — Top 10 clients par LTV", fontsize=14, fontweight="bold")
    ax.set_xlabel("LTV (€)")
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}€"))
    plt.tight_layout()
    plt.savefig(CHARTS / "kpi3_top10_ltv.png", dpi=150)
    plt.close()
    print("kpi3_top10_ltv.png")


def chart_cancellation_by_vendor():
    df = pd.read_csv(POWERBI / "kpi4_cancellation_by_vendor.csv").head(10)

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(df["vendor_id"], df["cancellation_rate"], color="tomato")
    ax.bar_label(bars, fmt="%.1f%%", padding=3)
    ax.set_title("KPI 4 — Taux d'annulation par vendeur (Top 10)", fontsize=14, fontweight="bold")
    ax.set_ylabel("Taux d'annulation (%)")
    ax.set_xticklabels(df["vendor_id"], rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(CHARTS / "kpi4_cancellation_by_vendor.png", dpi=150)
    plt.close()
    print("kpi4_cancellation_by_vendor.png")


def chart_monthly_churn():
    df = pd.read_csv(POWERBI / "kpi5_monthly_churn.csv")

    fig, ax = plt.subplots(figsize=(14, 5))
    ax.plot(df["month"], df["churn_rate"], marker="o", color="crimson", linewidth=2)
    ax.fill_between(df["month"], df["churn_rate"], alpha=0.15, color="crimson")
    ax.set_title("KPI 5 — Churn implicite mensuel (%)", fontsize=14, fontweight="bold")
    ax.set_ylabel("Churn rate (%)")
    ax.set_xticklabels(df["month"], rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(CHARTS / "kpi5_monthly_churn.png", dpi=150)
    plt.close()
    print("kpi5_monthly_churn.png")


def chart_yoy_revenue():
    df = pd.read_csv(POWERBI / "kpi6_yoy_revenue.csv")

    fig, ax1 = plt.subplots(figsize=(8, 5))
    bars = ax1.bar(df["year"], df["revenue_eur"], color="steelblue", label="Revenue €")
    ax1.bar_label(bars, fmt="%.0f€", padding=5)
    ax1.set_ylabel("Revenue (€)")
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}€"))

    # Secondary axis for YoY growth
    ax2 = ax1.twinx()
    ax2.plot(df["year"], df["yoy_growth"], marker="o", color="darkorange",
             linewidth=2, label="YoY growth %")
    ax2.set_ylabel("YoY Growth (%)")
    ax2.axhline(0, color="gray", linestyle="--", linewidth=0.8)

    ax1.set_title("KPI 6 — Annual Revenue & YoY Growth", fontsize=14, fontweight="bold")
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
    plt.tight_layout()
    plt.savefig(CHARTS / "kpi6_yoy_revenue.png", dpi=150)
    plt.close()
    print("kpi6_yoy_revenue.png")


if __name__ == "__main__":
    chart_mrr_by_category()
    chart_avg_basket_by_channel()
    chart_top10_ltv()
    chart_cancellation_by_vendor()
    chart_monthly_churn()
    chart_yoy_revenue()
    print(f"\n 6 charts saved in data/charts/")