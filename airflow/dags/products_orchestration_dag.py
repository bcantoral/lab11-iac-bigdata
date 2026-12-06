
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator


# Configuración general
default_args = {
    "owner": "ucv-bigdata",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}


def ingest_products():
    """
    Ejecuta la ingestión de productos desde DummyJSON.
    """
    import subprocess

    subprocess.run(
        ["python", "/opt/airflow/pipelines/products/ingest/ingest_products.py"],
        check=True,
    )


def bronze_to_silver():
    """
    Ejecuta la transformación Bronze a Silver.
    """
    import subprocess

    subprocess.run(
        [
            "spark-submit",
            "/opt/airflow/pipelines/products/glue_jobs/bronze_to_silver.py",
        ],
        check=True,
    )


def silver_to_gold():
    """
    Ejecuta la transformación Silver a Gold.
    """
    import subprocess

    subprocess.run(
        [
            "spark-submit",
            "/opt/airflow/pipelines/products/glue_jobs/silver_to_gold.py",
        ],
        check=True,
    )


with DAG(
    dag_id="products_orchestration",
    description="Orquestación del pipeline de productos Bronze, Silver y Gold",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["UCV", "BigData", "Products", "Iceberg"],
) as dag:

    task_ingest = PythonOperator(
        task_id="ingest_products",
        python_callable=ingest_products,
    )

    task_bronze_silver = PythonOperator(
        task_id="bronze_to_silver",
        python_callable=bronze_to_silver,
    )

    task_silver_gold = PythonOperator(
        task_id="silver_to_gold",
        python_callable=silver_to_gold,
    )

    # Dependencias del pipeline
    task_ingest >> task_bronze_silver >> task_silver_gold
