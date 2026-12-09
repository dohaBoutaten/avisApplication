"""DAG indépendant : Consommation Kafka et stockage Bronze dans MinIO. Déclenchement manuel depuis Airflow."""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="avis_apps_02_kafka_vers_bronze",
    description="Consommation Kafka et stockage Bronze dans MinIO",
    default_args={"owner": "IL-12", "retries": 1, "retry_delay": timedelta(minutes=5)},
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["IL-12", "PYTHON", "traitement_independant"],
) as dag:
    traitement = BashOperator(
        task_id="executer_traitement",
        bash_command='cd /opt/project && KAFKA_SERVER=kafka:29092 KAFKA_TOPIC=avis_apps MINIO_ENDPOINT=minio:9000 MINIO_ACCESS_KEY=admin MINIO_SECRET_KEY=password123 python /opt/project/datalake/kafka_to_bronze.py',
    )
