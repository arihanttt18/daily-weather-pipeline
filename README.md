
# 🌦 Daily Weather Pipeline (Airflow + MongoDB)

A **ready-to-run** daily weather data pipeline you can push to GitHub. It fetches current weather from OpenWeatherMap every day at a fixed time (IST), stores it to **MongoDB** for history, and exports a **CSV** + **Parquet** file in `data/` for easy analysis.

---

## ✨ Features
- **Airflow DAG** with daily schedule (cron).
- **OpenWeatherMap** API (free tier friendly).
- Saves to **MongoDB** (`weather_db.daily_weather`).
- Exports **CSV** and **Parquet** files in `data/`.
- **Docker + docker-compose**: zero local Python setup.
- Clean, production-style repo with pinned dependencies.

---

## 🧱 Project Structure
```
daily_weather_pipeline/
├─ dags/
│  └─ weather_dag.py
├─ scripts/
│  └─ fetch_weather.py
├─ data/                  # CSV/Parquet outputs land here
├─ logs/                  # Airflow logs
├─ plugins/               # (optional) custom plugins
├─ mongo_data/            # MongoDB volume
├─ .env                   # set your API key & city here
├─ docker-compose.yaml
├─ requirements.txt
├─ .gitignore
└─ README.md
```

---

## ⚙️ Setup (Local)

1) **Get an API key** from OpenWeatherMap: https://home.openweathermap.org/api_keys  
2) **Edit `.env`** (set `OPENWEATHER_API_KEY`, optionally change `CITY` and `RUN_HOUR_IST`).  
3) **Start services**:
```bash
docker-compose up
```
4) Open **Airflow UI** at http://localhost:8080 (user: `admin`, pass: `admin`).  
5) Enable the DAG **`daily_weather_pipeline`**.

> First run will also create `data/` files and insert a document in MongoDB.

---

## 🧪 Trigger a manual run
- In Airflow UI, toggle the DAG **on**, then click **Play ▶** to trigger.
- Or exec inside the container and run the callable directly:
```bash
docker exec -it weather_airflow bash -lc "python /opt/airflow/scripts/fetch_weather.py --run-once"
```

---

## 🔧 Config
All main settings are in `.env`:
- `OPENWEATHER_API_KEY` – your OpenWeatherMap key
- `CITY` – city name (e.g., `Delhi`, `Mumbai`, `Lucknow`)
- `MONGO_URI` – defaults to `mongodb://mongo:27017/`
- `MONGO_DB` – defaults to `weather_db`
- `MONGO_COLLECTION` – defaults to `daily_weather`
- `RUN_HOUR_IST` – hour of day (0–23) in Asia/Kolkata for the schedule

---

## 🗃️ Outputs
- **MongoDB**: one document per run with city, timestamp (UTC), temperature (°C), humidity, weather description.
- **Files** (in `data/`):
  - `weather_YYYY-MM-DD.csv`
  - `weather_YYYY-MM-DD.parquet`

---

## ❓ Troubleshooting

**Windows docker-compose version warning**  
We intentionally **omit** the `version:` key in `docker-compose.yaml` to avoid the warning.

**Airflow web UI not loading**  
Give it ~10–20 sec after containers start. Check logs:
```bash
docker logs -f weather_airflow
```

**Invalid API key / city**  
Airflow task will fail with a clear error. Update `.env` and **re-run** the task.

**Mongo connection**  
Ensure the `mongo` service is healthy. Check logs:
```bash
docker logs -f weather_mongo
```

---

## 📦 Ready for GitHub
This folder is clean and can be pushed as-is:
```bash
git init
git add .
git commit -m "feat: daily weather pipeline (Airflow+Mongo)"
git branch -M main
git remote add origin https://github.com/<your-username>/daily_weather_pipeline.git
git push -u origin main
```

MIT License © 2025
