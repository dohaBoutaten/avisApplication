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
# DAGs ENFANTS DANS L'ORDRE D'EXECUTION
# (dag_id enfant, nom court lisible affiché dans le graphe)
# ============================================================

CHILD_DAGS = [
    ("avis_apps_01_ingestion_kafka",           "01 - Ingestion Kafka"),
    ("avis_apps_02_kafka_vers_bronze",         "02 - Kafka vers Bronze"),
    ("avis_apps_03_bronze_vers_silver",        "03 - Bronze vers Silver"),
    ("avis_apps_04_silver_vers_gold",          "04 - Silver vers Gold"),
    ("avis_apps_05_export_avis_nettoyes",      "05 - Export avis nettoyés"),
    ("avis_apps_06_classification_mllib",      "06 - Classification MLlib"),
    ("avis_apps_07_classification_vers_gold",  "07 - Classification vers Gold"),
    ("avis_apps_08_controle_qualite",          "08 - Contrôle qualité"),
    ("avis_apps_09_export_dashboard",          "09 - Export dashboard"),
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
    tags=["avis-apps", "pipeline-global", "big-data"],
) as dag:

    previous_task = None

    for child_dag_id, display_name in CHILD_DAGS:

        # ex: "avis_apps_01_ingestion_kafka" -> "run_01_ingestion_kafka"
        short_id = child_dag_id.removeprefix("avis_apps_")

        current_task = TriggerDagRunOperator(
            # Identifiant technique (stable, unique)
            task_id=f"run_{short_id}",

            # Nom lisible affiché dans le graphe, la grille et les logs
            task_display_name=display_name,

            trigger_dag_id=child_dag_id,

            # Identifiant unique pour chaque exécution
            trigger_run_id="{{ run_id }}__" + child_dag_id,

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