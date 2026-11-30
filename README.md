# 📱 Analyse des avis sur les applications mobiles — IL-12

## 1. Présentation du projet

Ce projet consiste à concevoir et déployer une plateforme Big Data permettant d'analyser les avis des utilisateurs sur les applications mobiles.

L'objectif est de collecter et traiter les avis afin de les classer automatiquement en différentes catégories (bug, fonctionnalité demandée, éloge) et d'analyser leur sentiment.

Les résultats permettront aux développeurs de mieux comprendre les retours des utilisateurs et d'améliorer leurs applications.

## 2. Objectifs du projet

- Collecter des avis provenant du Google Play Store.
- Ingérer les données avec Apache Kafka.
- Stocker et organiser les données dans un Data Lake / Lakehouse.
- Nettoyer et analyser les avis avec Apache Spark.
- Classifier automatiquement les avis et analyser les sentiments.
- Visualiser les résultats à travers un tableau de bord.

## 3. Architecture globale

Sources de données → Kafka → Data Lake (Bronze) → Apache Hudi (Silver / Gold) → Apache Spark → Dashboard.

L'orchestration des traitements est assurée par Apache Airflow et le déploiement est réalisé avec Docker Compose.

## 4. Technologies utilisées

- **Python** : collecte et ingestion des données.
- **Apache Kafka** : ingestion des avis.
- **MinIO** : stockage des données.
- **Apache Hudi** : gestion du Lakehouse.
- **Apache Spark & MLlib** : traitement et classification.
- **Apache Airflow** : orchestration.
- **Apache Superset** : visualisation.
- **Docker & Docker Compose** : déploiement.
- **Git & GitHub** : gestion de versions et collaboration.

## 5. Organisation du travail

- **Étudiant 1** : sources de données et ingestion Kafka.
- **Étudiant 2** : Data Lake et Lakehouse Hudi.
- **Étudiant 3** : traitements Spark et Machine Learning.
- **Étudiant 4** : orchestration Airflow et tableau de bord.

## 6. Source des données

Dataset : Google Play Store Apps — Kaggle.

Lien : https://www.kaggle.com/datasets/lava18/google-play-store-apps

Fichier utilisé : `googleplaystore_user_reviews.csv`.

Ce fichier contient les avis des utilisateurs ainsi que des informations relatives à leur sentiment.

Attribution : L. Gupta, « Google Play Store Apps », février 2019.

Licence : CC BY-SA 4.0.

## 7. Structure du projet

```text
avisApplication/
├── data/
│   └── raw/
│       └── googleplaystore_user_reviews.csv
├── ingestion/
│   └── producer.py
├── docker-compose.yml
├── requirements.txt
├── .gitignore
└── README.md
```

## 8. Lancement de l'ingestion Kafka

### Prérequis

- Docker Desktop
- Python
- Les dépendances du fichier `requirements.txt`

### 1. Démarrer Kafka

```bash
docker compose up -d
```

### 2. Créer le topic Kafka

```bash
docker exec avis-kafka /opt/kafka/bin/kafka-topics.sh --create --topic avis_apps --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
```

### 3. Installer les dépendances Python

```bash
python -m pip install -r requirements.txt
```

### 4. Lancer le producteur

```bash
python ingestion/producer.py
```

Le producteur lit le fichier CSV et envoie les avis vers le topic Kafka `avis_apps`.

## 9. Filière

Ingénierie Logicielle (IL) — Sujet IL-12.