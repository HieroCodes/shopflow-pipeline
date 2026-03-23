import pandas as pd
import numpy as np
from faker import Faker
import json
import os
import random
from datetime import date

fake = Faker('fr_FR')
random.seed(42)
np.random.seed(42)

os.makedirs("data/raw", exist_ok=True)

# ─── Constantes ───────────────────────────────────────────────
CATEGORIES = ["Electronics", "electronic", "ELEC", "Clothing", "clothing", "CLOTH",
               "Home", "HOME", "Food", "FOOD", "Sports", "sports"]

CHANNELS = ["organic", "paid_search", "social_media", "email", "referral"]
STATUSES = ["completed", "cancelled", "pending"]
VENDORS = [f"vendor_{i:03d}" for i in range(1, 21)]

# ─── 1. Catalogue produits (avec données sales) ────────────────
def generate_products(n=200):
    rows = []
    for i in range(1, n + 1):
        category = random.choice(CATEGORIES)
        price = round(random.uniform(5, 999), 2)

        # ~10% de prix null
        if random.random() < 0.10:
            price = None

        rows.append({
            "product_id": f"PROD-{i:04d}",
            "name": fake.catch_phrase(),
            "category": category,
            "vendor_id": random.choice(VENDORS),
            "base_price_eur": price,
        })

    pd.DataFrame(rows).to_csv("data/raw/products_catalog.csv", index=False)
    print(f"✅ products_catalog.csv — {n} produits générés")


# ─── 2. Commandes legacy CSV 2022-2023 (très sales) ────────────
def random_bad_date():
    """Génère une date intentionnellement malformée."""
    base = fake.date_between(start_date="-3y", end_date="-1y")
    fmt = random.choice([
        base.strftime("%Y%d%m"),       # 20230514  → jour/mois inversés
        base.strftime("%d/%m-%Y"),     # 14/05-2023
        base.strftime("%m.%d.%Y"),     # 05.14.2023
        str(base),                     # format correct (pour avoir un mix)
    ])
    return fmt

def generate_legacy_orders(n=1500):
    product_ids = [f"PROD-{i:04d}" for i in range(1, 201)]
    customer_ids = [f"CUST-{i:04d}" for i in range(1, 301)]
    rows = []

    for i in range(1, n + 1):
        amount = round(random.uniform(10, 2000), 2)

        # ~5% montants négatifs
        if random.random() < 0.05:
            amount = -amount

        # ~4% product_id manquant
        product_id = random.choice(product_ids) if random.random() > 0.04 else None

        # ~3% customer_id manquant
        customer_id = random.choice(customer_ids) if random.random() > 0.03 else None

        rows.append({
            "order_id": f"ORD-LEGACY-{i:05d}",
            "customer_id": customer_id,
            "product_id": product_id,
            "order_date": random_bad_date(),
            "quantity": random.randint(1, 10),
            "amount": amount,
            "currency": "EUR",
            "status": random.choices(STATUSES, weights=[75, 15, 10])[0],
        })

    df = pd.DataFrame(rows)

    # ~3% doublons exacts
    duplicates = df.sample(frac=0.03, random_state=42)
    df = pd.concat([df, duplicates]).reset_index(drop=True)

    df.to_csv("data/raw/orders_legacy.csv", index=False)
    print(f"✅ orders_legacy.csv — {len(df)} lignes générées (dont doublons)")


# ─── 3. Commandes API JSON 2024 (devise mixte, champs manquants) ─
def generate_api_orders(n=800):
    product_ids = [f"PROD-{i:04d}" for i in range(1, 201)]
    customer_ids = [f"CUST-{i:04d}" for i in range(1, 301)]
    records = []

    for i in range(1, n + 1):
        currency = random.choice(["EUR", "USD"])
        amount = round(random.uniform(10, 2000), 2)

        record = {
            "order_id": f"ORD-API-{i:05d}",
            "customer_id": random.choice(customer_ids),
            "product_id": random.choice(product_ids),
            "order_date": fake.date_between(start_date=date(2024, 1, 1), end_date=date(2024, 12, 31)).isoformat(),
            "quantity": random.randint(1, 10),
            "amount": amount,
            "currency": currency,
            "status": random.choices(STATUSES, weights=[75, 15, 10])[0],
        }

        # ~5% sans product_id
        if random.random() < 0.05:
            del record["product_id"]

        # ~3% sans customer_id
        if random.random() < 0.03:
            del record["customer_id"]

        # ~2% sans amount (champ absent)
        if random.random() < 0.02:
            del record["amount"]

        records.append(record)

    with open("data/raw/orders_api.json", "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)

    print(f"✅ orders_api.json — {n} enregistrements générés")


# ─── 4. Clients ────────────────────────────────────────────────
def generate_customers(n=300):
    rows = []
    for i in range(1, n + 1):
        rows.append({
            "customer_id": f"CUST-{i:04d}",
            "name": fake.name(),
            "email": fake.email(),
            "country": random.choice(["FR", "BE", "CH", "CA", "SN"]),
            "acquisition_channel": random.choice(CHANNELS),
            "created_at": fake.date_between(start_date="-4y", end_date="-6m").isoformat(),
        })

    pd.DataFrame(rows).to_csv("data/raw/customers.csv", index=False)
    print(f"✅ customers.csv — {n} clients générés")


# ─── Exécution ─────────────────────────────────────────────────
if __name__ == "__main__":
    print("🚀 Génération des données synthétiques...\n")
    generate_customers()
    generate_products()
    generate_legacy_orders()
    generate_api_orders()
    print("\n✅ Toutes les données sont dans data/raw/")