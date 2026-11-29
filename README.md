# 📱 Analyse des avis sur les applications mobiles — IL-12

## 1. Présentation du projet

Ce projet consiste à concevoir et déployer une plateforme Big Data permettant d'analyser les avis des utilisateurs sur les applications mobiles.

L'objectif est de collecter et traiter un grand volume d'avis afin de les classer automatiquement en différentes catégories (bug, fonctionnalité demandée, éloge) et d'analyser leur sentiment.

Les résultats permettront aux développeurs de mieux comprendre les retours des utilisateurs et d'améliorer leurs applications.

## 2. Objectifs du projet

- Collecter des avis provenant du Google Play Store.
- Ingérer les données en temps réel avec Apache Kafka.
- Stocker et organiser les données dans un Data Lake / Lakehouse.
- Nettoyer et analyser les avis avec Apache Spark.
- Classifier automatiquement les avis et analyser les sentiments.
- Visualiser les résultats à travers un tableau de bord.

## 3. Architecture globale

La plateforme repose sur l'architecture suivante :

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