
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import os
import pendulum

# Read schedule hour from env (IST)
RUN_HOUR_IST = int(os.getenv("RUN_HOUR_IST", "9"))
local_tz = pendulum.timezone("Asia/Kolkata")

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "email_on_failure": False,
    "retries": 1,
}

with DAG(
    dag_id="daily_weather_pipeline",
    description="Fetch daily weather and store to MongoDB + files",
    schedule=f"0 {RUN_HOUR_IST} * * *",
    start_date=datetime(2025, 1, 1, tzinfo=local_tz),
    catchup=False,
    default_args=default_args,
    tags=["weather", "daily", "mongo"],
) as dag:

    def _run():
        # Import here to ensure path resolution inside Airflow worker
        from scripts.fetch_weather import fetch_and_store_weather
        fetch_and_store_weather()

    fetch_task = PythonOperator(
        task_id="fetch_weather",
        python_callable=_run,
    )

    fetch_task
