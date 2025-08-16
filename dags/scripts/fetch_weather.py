import requests
import json
import os
from datetime import datetime

def fetch_and_store_weather():
    # 🔑 Tumhari API key
    api_key = "8fcda3d18d6a06229ac01dd4396de29d"
    city = "Delhi"   # Agar city change karni ho to yaha badal do

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

    response = requests.get(url)
    data = response.json()

    if response.status_code != 200:
        raise Exception(f"Failed to fetch weather data: {data}")

    # Data folder bana lo
    os.makedirs("/opt/airflow/data", exist_ok=True)

    # File naam timestamp ke sath (har din ka alag save hoga)
    filename = f"/opt/airflow/data/weather_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    with open(filename, "w") as f:
        json.dump(data, f, indent=4)

    print(f"✅ Weather data saved to {filename}")
    return filename
