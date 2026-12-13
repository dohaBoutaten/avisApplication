"""DAG indépendant : Export des données pour le dashboard Streamlit. Déclenchement manuel depuis Airflow."""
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
    dag_id="avis_apps_09_export_dashboard",
    description="Export des données pour le dashboard Streamlit",
    default_args={"owner": "IL-12", "retries": 1, "retry_delay": timedelta(minutes=5)},
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["IL-12", "SPARK", "traitement_independant"],
) as dag:

    export_dashboard = BashOperator(
        # Identifiant technique (unique dans le DAG)
        task_id="export_dashboard",

        # Nom lisible affiché dans le graphe et la grille
        task_display_name="Export des données du dashboard",

        bash_command=f'docker exec avis-spark bash -lc "spark-submit --jars {JARS} /app/dashboard/export_dashboard_data.py"',
    )