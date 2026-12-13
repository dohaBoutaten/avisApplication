"""DAG indépendant : Intégration des résultats de classification dans Gold Hudi. Déclenchement manuel depuis Airflow."""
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
    dag_id="avis_apps_07_classification_vers_gold",
    description="Intégration des résultats de classification dans Gold Hudi",
    default_args={"owner": "IL-12", "retries": 1, "retry_delay": timedelta(minutes=5)},
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["IL-12", "SPARK", "traitement_independant"],
) as dag:

    classification_vers_gold = BashOperator(
        # Identifiant technique (unique dans le DAG)
        task_id="classification_vers_gold",

        # Nom lisible affiché dans le graphe et la grille
        task_display_name="Intégration de la classification dans Gold",

        bash_command=f'docker exec avis-spark bash -lc "spark-submit --jars {JARS} /app/datalake/classification_to_gold_hudi.py"',
    )