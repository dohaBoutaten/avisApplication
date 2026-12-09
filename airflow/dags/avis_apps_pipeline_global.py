
"""
DAG GLOBAL - AVIS APPLICATIONS
Orchestration séquentielle des 11 DAGs enfants.

Chaque DAG enfant doit terminer avec SUCCESS
avant le lancement du DAG suivant.

Utilise le mode deferrable pour libérer le slot
du SequentialExecutor pendant l'attente.
"""

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.trigger_dagrun import TriggerDagRunOperator


# ============================================================
# LISTE DES DAGs ENFANTS DANS L'ORDRE D'EXECUTION
# ============================================================

CHILD_DAGS = [
    "avis_apps_01_ingestion_kafka",
    "avis_apps_02_kafka_vers_bronze",
    "avis_apps_03_bronze_vers_silver",
    "avis_apps_04_silver_vers_gold",
    "avis_apps_05_export_avis_nettoyes",
    "avis_apps_06_classification_mllib",
    "avis_apps_07_classification_vers_gold",
    "avis_apps_08_topics_lda",
    "avis_apps_09_lda_vers_gold",
    "avis_apps_10_controle_qualite",
    "avis_apps_11_export_dashboard",
]


# ============================================================
# CONFIGURATION
# ============================================================

default_args = {
    "owner": "avis_application",
    "depends_on_past": False,
    "retries": 0,
}


# ============================================================
# DAG GLOBAL
# ============================================================

with DAG(
    dag_id="avis_apps_pipeline_global",

    description=(
        "Orchestration séquentielle complète "
        "du projet Analyse des avis mobiles"
    ),

    start_date=datetime(2026, 1, 1),

    schedule=None,
    catchup=False,

    max_active_runs=1,
    max_active_tasks=1,

    default_args=default_args,

    dagrun_timeout=timedelta(hours=12),

    tags=[
        "avis-apps",
        "pipeline-global",
        "big-data",
    ],

) as dag:

    previous_task = None

    for index, child_dag_id in enumerate(CHILD_DAGS, start=1):

        current_task = TriggerDagRunOperator(

            task_id=f"executer_dag_{index:02d}",

            trigger_dag_id=child_dag_id,

            # Identifiant unique pour chaque exécution
            trigger_run_id=(
                "{{ run_id }}__"
                f"{child_dag_id}"
            ),

            # Attendre la fin réelle du DAG enfant
            wait_for_completion=True,

            # IMPORTANT : libérer le slot pendant l'attente
            deferrable=True,

            poke_interval=15,

            # Continuer uniquement si le DAG enfant réussit
            allowed_states=["success"],

            # Arrêter la chaîne en cas d'échec
            failed_states=["failed"],

            reset_dag_run=False,

        )

        # Dépendance séquentielle
        if previous_task is not None:
            previous_task >> current_task

        previous_task = current_task
