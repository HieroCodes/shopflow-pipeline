from etl.extract import extract_all
from etl.transform import transform_all
from etl.load import load_all
import time

def run():
    start = time.time()
    print("🚀 Démarrage du pipeline ShopFlow...\n")

    print("📥 Extracting sources...")
    sources = extract_all()
    for name, df in sources.items():
        print(f"   └─ {name} : {len(df)} rows")

    print("\n🔧 Transforming and cleaning...")
    data = transform_all(sources)
    print(f"   └─ orders clean    : {len(data['orders'])} rows")
    print(f"   └─ quarantine      : {len(data['quarantine'])} isolated rows")

    print("\n Loading into PostgreSQL...")
    load_all(data)

    elapsed = round(time.time() - start, 2)
    print(f"\n Pipeline completed ✅ in {elapsed}s")

if __name__ == "__main__":
    run()