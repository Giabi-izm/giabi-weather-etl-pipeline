from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from datetime import datetime

from extract_task import extract_task
from raw_load_task import raw_load_task
from transform_task import transform_task
from load_task import load_task
from check_task import check_task

with DAG(
    dag_id="weather_etl_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False
) as dag:

    extract = PythonOperator(
        task_id="extract",
        python_callable=extract_task
    )

    transform = PythonOperator(
        task_id="transform",
        python_callable=transform_task
    )

    raw_load = PythonOperator(
        task_id="raw_load",
        python_callable=raw_load_task
    )

    load = PythonOperator(
        task_id="load",
        python_callable=load_task
    )

    check = PythonOperator(
        task_id="check_output",
        python_callable=check_task
    )

    extract >> raw_load
    extract >> transform >> load >> check
