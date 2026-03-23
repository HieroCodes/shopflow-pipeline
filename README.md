# ShopFlow Analytics Pipeline

> Pipeline de données end-to-end pour une marketplace e-commerce multi-vendeurs.
> Ingestion multi-source → Nettoyage → Modélisation → KPIs business → Visualisations

---

## Contexte

**ShopFlow** est une marketplace fictive mais réaliste, utilisée ici comme terrain de simulation pour un pipeline de données complet.

Les données proviennent de **3 sources hétérogènes** :
- Un export CSV legacy (2022–2023) avec des données sales
- Une API JSON simulée (2024) avec des devises mixtes
- Un catalogue produit CSV avec des valeurs manquantes

L'objectif : **unifier, nettoyer, modéliser et analyser** ces données pour produire des KPIs décisionnels.

---

## Objectifs du pipeline

| Objectif | Détail |
|---|---|
|  Ingestion multi-source | CSV + JSON dans un pipeline unifié |
|  Nettoyage robuste | Dates malformées, doublons, montants invalides |
|  Normalisation devise | Conversion USD → EUR automatique |
|  Modélisation data warehouse | Schéma en étoile (Fact + Dimensions) |
|  KPIs business | CA, LTV, churn, panier moyen, YoY |
|  Visualisations | Graphiques matplotlib intégrés |

---

## Architecture du projet

```
shopflow-pipeline/
│
├── data/
│   ├── raw/                   ← Données brutes (CSV + JSON)
│   └── processed/             ← Données nettoyées
│
├── etl/
│   ├── extract.py             ← Lecture et chargement des sources
│   ├── transform.py           ← Nettoyage + enrichissement
│   ├── load.py                ← Chargement vers PostgreSQL
│   └── pipeline.py            ← Orchestrateur principal
│
├── models/
│   ├── dim_customers.py       ← Table dimension clients
│   ├── dim_products.py        ← Table dimension produits
│   └── fact_orders.py         ← Table de faits commandes
│
├── analytics/
│   ├── kpis.sql               ← Requêtes SQL analytiques
│   └── kpis.py                ← Même logique en Pandas
│
├── notebooks/
│   └── exploration.ipynb      ← Analyse exploratoire + graphiques
│
├── tests/
│   └── test_transform.py      ← Tests unitaires ETL
│
├── generate_data.py           ← Générateur de données synthétiques
├── requirements.txt
├── .env.example
└── README.md
```

---

## Flux de données

```
┌─────────────────────────────────────────────────┐
│                   SOURCES RAW                   │
│                                                 │
│  orders_legacy.csv   orders_api.json   products │
│  (2022–2023)         (2024)            catalog  │
└────────────┬─────────────┬────────────┬─────────┘
             │             │            │
             ▼             ▼            ▼
┌─────────────────────────────────────────────────┐
│                  ETL PIPELINE                   │
│                                                 │
│  1. Extract   →   lecture multi-format          │
│  2. Transform →   nettoyage + normalisation     │
│  3. Load      →   PostgreSQL (schéma étoile)    │
└─────────────────────────┬───────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────┐
│               DATA WAREHOUSE (PostgreSQL)       │
│                                                 │
│   dim_customers    dim_products    fact_orders  │
└─────────────────────────┬───────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────┐
│                  ANALYTICS LAYER                │
│                                                 │
│   KPIs SQL + Pandas    │    Visualisations      │
└─────────────────────────────────────────────────┘
```

---

## Modèle de données — Schéma en étoile

```
           ┌──────────────────┐
           │   dim_customers  │
           │──────────────────│
           │ customer_id (PK) │
           │ name             │
           │ email            │
           │ country          │
           │ acquisition_channel│
           └────────┬─────────┘
                    │
┌───────────────────▼──────────────────────────────┐
│                  fact_orders                     │
│───────────────────────────���──────────────────────│
│ order_id (PK)                                    │
│ customer_id (FK) ─────────────────────────────► dim_customers
│ product_id (FK)  ─────────────────────────────► dim_products
│ order_date                                       │
│ quantity                                         │
│ unit_price_eur                                   │
│ total_eur                                        │
│ status  (completed / cancelled / pending)        │
│ source  (legacy_csv / api_json)                  │
└──────────────────────────────────────────────────┘
                    │
           ┌────────▼─────────┐
           │   dim_products   │
           │──────────────────│
           │ product_id (PK)  │
           │ name             │
           │ category         │
           │ vendor_id        │
           │ base_price_eur   │
           └──────────────────┘
```

---

## Problèmes data traités

| Problème | Source | Solution appliquée |
|---|---|---|
| Dates malformées (`20231405`, `14/05-2023`) | CSV legacy | Parsing multi-format avec fallback |
| Montants négatifs | CSV legacy | Flaggés et exclus du CA, conservés pour audit |
| Doublons exacts | CSV legacy | Déduplication sur `order_id` |
| Champs manquants (`product_id`, `customer_id`) | JSON API | Lignes isolées dans table `quarantine` |
| Devises mixtes (USD / EUR) | JSON API | Conversion avec taux fixe documenté |
| Catégories incohérentes (`Electronics`, `electronic`, `ELEC`) | Catalogue | Normalisation par mapping dictionnaire |
| Prix null | Catalogue | Remplacement par médiane de la catégorie |

---

## KPIs calculés

### 1. Revenue mensuel (MRR) par catégorie

> Évolution du chiffre d'affaires mois par mois, ventilé par catégorie produit.

![KPI 1 — MRR par catégorie](data/charts/kpi1_mrr_by_category.png)

---

### 2. Panier moyen par canal d'acquisition

> Quel canal ramène les clients qui dépensent le plus ?

![KPI 2 — Panier moyen par canal](data/charts/kpi2_avg_basket_by_channel.png)

---

### 3. Top 10 clients par Lifetime Value (LTV)

> Clients les plus précieux sur toute la période.

![KPI 3 — Top 10 LTV](data/charts/kpi3_top10_ltv.png)

---

### 4. Taux d'annulation par vendeur

> Identifier les vendeurs avec le plus de commandes annulées.

![KPI 4 — Annulations par vendeur](data/charts/kpi4_cancellation_by_vendor.png)

---

### 5. Churn implicite mensuel

> Clients présents le mois M-1 et absents en M.

![KPI 5 — Churn mensuel](data/charts/kpi5_monthly_churn.png)

---

### 6. Évolution Year-over-Year (YoY) du CA

> Comparaison 2023 → 2024 → 2025 du chiffre d'affaires global.

![KPI 6 — YoY Revenue](data/charts/kpi6_yoy_revenue.png)

---

## Installation

```bash
git clone https://github.com/HieroCodes1/shopflow-pipeline.git
cd shopflow-pipeline

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env      # renseigner les credentials PostgreSQL
```

---

## Lancer le pipeline

```bash
# 1. Générer les données synthétiques
python generate_data.py

# 2. Lancer le pipeline complet
python etl/pipeline.py

# 3. Consulter les KPIs
python analytics/kpis.py
```

---

## Tests

```bash
pytest tests/
```

---

## Stack technique

| Outil | Rôle |
|---|---|
| Python 3.11 | Langage principal |
| Pandas | Transformation et nettoyage |
| SQLAlchemy | ORM + connexion PostgreSQL |
| PostgreSQL | Data warehouse |
| Matplotlib / Seaborn | Visualisations |
| Faker | Génération données synthétiques |
| python-dotenv | Gestion des variables d'environnement |
| Pytest | Tests unitaires |

---

## Auteur

**Borel SONNA** — Data Engineer & AI

[![LinkedIn](https://img.shields.io/badge/LinkedIn-blue?style=flat&logo=linkedin)](https://linkedin.com/in/borel-sonna)
[![GitHub](https://img.shields.io/badge/GitHub-black?style=flat&logo=github)](https://github.com/HieroCodes1)

---

> *Projet réalisé dans le cadre d'un test technique visant à décrocher une mission freelance pour un client e-commerce.*