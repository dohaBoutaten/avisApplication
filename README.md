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
├── datalake/
│   ├── kafka_to_bronze.py
│   ├── bronze_to_silver_hudi.py
│   └── silver_to_gold_hudi.py
├── jars/
├── docker-compose.yml
├── requirements.txt
├── .gitignore
└── README.md

## 8. Lancement de l'ingestion Kafka

### Prérequis

- Docker Desktop
- Python
- Les dépendances du fichier `requirements.txt`

### 1. Démarrer Kafka et MinIO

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

## 9. Lancement du Data Lake et du Lakehouse Hudi

### Accès MinIO

- Console : `http://localhost:9001`
- Identifiants : `admin` / `password123`
- Bucket : `datalake`

### 1. Ingestion vers la couche Bronze

```bash
python datalake/kafka_to_bronze.py
```

Le script lit les messages du topic `avis_apps` et stocke les données brutes dans `s3a://datalake/bronze/avis_apps/`.

### 2. Télécharger les JARs Spark locaux (Hudi et S3A)

```powershell
mkdir jars -Force
curl.exe -L -C - --retry 5 -o jars/hudi-spark3.5-bundle_2.12-0.15.0.jar [https://repo1.maven.org/maven2/org/apache/hudi/hudi-spark3.5-bundle_2.12/0.15.0/hudi-spark3.5-bundle_2.12-0.15.0.jar](https://repo1.maven.org/maven2/org/apache/hudi/hudi-spark3.5-bundle_2.12/0.15.0/hudi-spark3.5-bundle_2.12-0.15.0.jar)
curl.exe -L -C - --retry 5 -o jars/hadoop-aws-3.3.4.jar [https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-aws/3.3.4/hadoop-aws-3.3.4.jar](https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-aws/3.3.4/hadoop-aws-3.3.4.jar)
curl.exe -L -C - --retry 5 -o jars/aws-java-sdk-bundle-1.12.262.jar [https://repo1.maven.org/maven2/com/amazonaws/aws-java-sdk-bundle/1.12.262/aws-java-sdk-bundle-1.12.262.jar](https://repo1.maven.org/maven2/com/amazonaws/aws-java-sdk-bundle/1.12.262/aws-java-sdk-bundle-1.12.262.jar)
```

### 3. Générer la couche Silver (Apache Hudi)

```powershell
docker run --rm --network avisapplication_default -v "${PWD}:/app" -w /app local-pyspark:3.5.1 spark-submit --jars /app/jars/hudi-spark3.5-bundle_2.12-0.15.0.jar,/app/jars/hadoop-aws-3.3.4.jar,/app/jars/aws-java-sdk-bundle-1.12.262.jar datalake/bronze_to_silver_hudi.py
```

Le script nettoie et déduplique les avis puis crée la table transactionnelle Hudi dans `s3a://datalake/silver/avis_apps_hudi`.

### 4. Générer la couche Gold (Apache Hudi)

```powershell
docker run --rm --network avisapplication_default -v "${PWD}:/app" -w /app local-pyspark:3.5.1 spark-submit --jars /app/jars/hudi-spark3.5-bundle_2.12-0.15.0.jar,/app/jars/hadoop-aws-3.3.4.jar,/app/jars/aws-java-sdk-bundle-1.12.262.jar datalake/silver_to_gold_hudi.py
```

Le script produit les tables agrégées (moyennes et KPI) dans `s3a://datalake/gold/`.

## 10. Filière

Ingénierie Logicielle (IL) — Sujet IL-12.