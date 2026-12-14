"""DAG indépendant : Préparation et export des avis nettoyés. Déclenchement manuel depuis Airflow."""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

# Jars nécessaires à Spark pour lire/écrire Hudi sur MinIO (S3)
JARS = ",".join([
    "/app/jars/hudi-spark3.5-bundle_2.12-0.15.0.jar",
    "/app/jars/hadoop-aws-3.3.4.jar",
    "/app/jars/aws-java-sdk-bundle-1.12.262.jar",
])

with DAG(
    dag_id="avis_apps_05_export_avis_nettoyes",
    description="Préparation et export des avis nettoyés",
    default_args={"owner": "IL-12", "retries": 1, "retry_delay": timedelta(minutes=5)},
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["IL-12", "SPARK", "traitement_independant"],
) as dag:

    export_avis_nettoyes = BashOperator(
        # Identifiant technique (unique dans le DAG)
        task_id="export_avis_nettoyes",

        # Nom lisible affiché dans le graphe et la grille
        task_display_name="Export des avis nettoyés",

        bash_command=f'docker exec avis-spark bash -lc "spark-submit --jars {JARS} /app/spark/07_export_clean_data.py"',
    )