"""DAG indépendant : Contrôle qualité des données Bronze/Silver/Gold. Déclenchement manuel depuis Airflow."""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="avis_apps_10_controle_qualite",
    description="Contrôle qualité des données Bronze/Silver/Gold",
    default_args={"owner": "IL-12", "retries": 1, "retry_delay": timedelta(minutes=5)},
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["IL-12", "SPARK", "traitement_independant"],
) as dag:
    traitement = BashOperator(
        task_id="executer_traitement",
        bash_command='docker exec avis-spark bash -lc "spark-submit --jars /app/jars/hudi-spark3.5-bundle_2.12-0.15.0.jar,/app/jars/hadoop-aws-3.3.4.jar,/app/jars/aws-java-sdk-bundle-1.12.262.jar /app/datalake/data_quality_check.py"',
    )
