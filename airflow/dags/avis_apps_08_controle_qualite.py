"""DAG indépendant : Contrôle qualité des données Bronze/Silver/Gold. Déclenchement manuel depuis Airflow."""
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
    dag_id="avis_apps_08_controle_qualite",
    description="Contrôle qualité des données Bronze/Silver/Gold",
    default_args={"owner": "IL-12", "retries": 1, "retry_delay": timedelta(minutes=5)},
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["IL-12", "SPARK", "traitement_independant"],
) as dag:

    controle_qualite = BashOperator(
        # Identifiant technique (unique dans le DAG)
        task_id="controle_qualite",

        # Nom lisible affiché dans le graphe et la grille
        task_display_name="Contrôle qualité Bronze/Silver/Gold",

        bash_command=f'docker exec avis-spark bash -lc "spark-submit --jars {JARS} /app/datalake/data_quality_check.py"',
    )