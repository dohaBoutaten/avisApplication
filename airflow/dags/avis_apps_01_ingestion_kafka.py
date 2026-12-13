"""DAG indépendant : Ingestion des avis vers Kafka. Déclenchement manuel depuis Airflow."""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="avis_apps_01_ingestion_kafka",
    description="Ingestion des avis vers Kafka",
    default_args={"owner": "IL-12", "retries": 1, "retry_delay": timedelta(minutes=5)},
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["IL-12", "PYTHON", "traitement_independant"],
) as dag:

    ingestion_avis_vers_kafka = BashOperator(
        # Identifiant technique (unique dans le DAG)
        task_id="ingestion_avis_vers_kafka",

        # Nom lisible affiché dans le graphe et la grille
        task_display_name="Ingestion des avis vers Kafka",

        bash_command="cd /opt/project && python /opt/project/ingestion/producer.py",

        # Variables d'environnement du script (ajoutées à l'environnement existant)
        env={
            "KAFKA_SERVER": "kafka:29092",
            "KAFKA_TOPIC": "avis_apps",
            "MINIO_ENDPOINT": "minio:9000",
            "MINIO_ACCESS_KEY": "admin",
            "MINIO_SECRET_KEY": "password123",
        },
        append_env=True,
    )