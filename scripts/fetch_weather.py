
import os
import json
from datetime import datetime, timezone
import requests
import pandas as pd
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")
CITY = os.getenv("CITY", "Delhi")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongo:27017/")
DB_NAME = os.getenv("MONGO_DB", "weather_db")
COLLECTION_NAME = os.getenv("MONGO_COLLECTION", "daily_weather")
DATA_DIR = os.getenv("DATA_DIR", "/opt/airflow/data")

def _ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)

def _fetch_weather():
    if not API_KEY or API_KEY == "REPLACE_WITH_YOUR_KEY":
        raise ValueError("OPENWEATHER_API_KEY not set in .env")
    url = f"http://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    j = r.json()
    if "main" not in j or "weather" not in j:
        raise RuntimeError(f"Unexpected response: {json.dumps(j)[:500]}")
    return {
        "city": CITY,
        "ts_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
        "temperature_c": j["main"]["temp"],
        "humidity": j["main"]["humidity"],
        "pressure": j["main"].get("pressure"),
        "wind_speed": j.get("wind", {}).get("speed"),
        "weather": j["weather"][0]["description"],
        "raw": j,
    }

def _save_files(record: dict):
    _ensure_dirs()
    date_str = datetime.now(timezone.utc).date().isoformat()
    csv_path = os.path.join(DATA_DIR, f"weather_{date_str}.csv")
    parquet_path = os.path.join(DATA_DIR, f"weather_{date_str}.parquet")

    flat = {k: v for k, v in record.items() if k != "raw"}
    df = pd.DataFrame([flat])
    df.to_csv(csv_path, index=False)
    try:
        df.to_parquet(parquet_path, index=False)
    except Exception as e:
        print(f"Parquet save failed (non-fatal): {e}")

    print(f"Saved files: {csv_path}, {parquet_path}")

def _save_mongo(record: dict):
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    db[COLLECTION_NAME].insert_one(record)
    print(f"Inserted into MongoDB: {DB_NAME}.{COLLECTION_NAME}")

def fetch_and_store_weather():
    rec = _fetch_weather()
    _save_files(rec)
    _save_mongo(rec)
    print("✅ Weather data saved to CSV/Parquet & MongoDB")

if __name__ == "__main__":
    # Allows quick manual test: python fetch_weather.py --run-once (still uses env vars)
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-once", action="store_true", help="Run once using env vars")
    args = parser.parse_args()
    if args.run_once or True:
        fetch_and_store_weather()
