# 📱 Analyse des avis sur les applications mobiles — IL-12

## 1. Présentation du projet

Ce projet consiste à concevoir et déployer une plateforme Big Data permettant de collecter, stocker et analyser les avis des utilisateurs sur les applications mobiles.

L'objectif est d'exploiter les avis provenant du Google Play Store afin d'étudier les sentiments des utilisateurs (positif, négatif et neutre), d'identifier les tendances et de produire des résultats exploitables.

## 2. Objectifs du projet

- Collecter les avis des utilisateurs.
- Ingérer les données avec Apache Kafka.
- Stocker les données dans un Data Lake organisé en couches Bronze, Silver et Gold.
- Nettoyer et transformer les données avec Apache Spark.
- Analyser les sentiments avec Spark SQL.
- Appliquer les techniques de Machine Learning avec Spark MLlib.
- Classifier automatiquement les avis et évaluer le modèle.
- Identifier les thèmes principaux des avis avec LDA.
- Intégrer les résultats analytiques dans le Data Lake avec Apache Hudi.

## 3. Architecture globale

Sources de données → Kafka → Data Lake (Bronze) → Apache Hudi (Silver) → Apache Spark / MLlib → Apache Hudi (Gold).

Les résultats analytiques sont stockés dans MinIO et organisés sous forme de tables Hudi afin de faciliter leur exploitation.

L'environnement est déployé avec Docker Compose.

## 4. Technologies utilisées

- **Python** : scripts de collecte et de traitement.
- **Apache Kafka** : ingestion des avis.
- **MinIO** : stockage objet du Data Lake.
- **Apache Spark** : traitement distribué des données.
- **Spark SQL** : analyse des sentiments.
- **Spark MLlib** : TF-IDF, classification et LDA.
- **Apache Hudi** : gestion des tables Silver et Gold.
- **Docker & Docker Compose** : environnement d'exécution.
- **Git & GitHub** : gestion de versions et collaboration.

## 5. Organisation du travail

- **Étudiant 1** : collecte des données et ingestion Kafka.
- **Étudiant 2** : Data Lake et intégration Apache Hudi.
- **Étudiant 3** : traitements Apache Spark, Spark SQL et Machine Learning.
- **Étudiant 4** : orchestration et visualisation des résultats.

## 6. Source des données

Dataset : Google Play Store Apps — Kaggle.

Lien : [https://www.kaggle.com/datasets/lava18/google-play-store-apps](https://www.kaggle.com/datasets/lava18/google-play-store-apps)

Fichier utilisé : `googleplaystore_user_reviews.csv`.

Les principales colonnes exploitées sont :

- `App`
- `Translated_Review`
- `Sentiment`
- `Sentiment_Polarity`
- `Sentiment_Subjectivity`

Attribution : L. Gupta, « Google Play Store Apps », février 2019.

Licence : CC BY-SA 4.0.

## 7. Structure du projet

```text
avisApplication/
├── data/
│   ├── raw/
│   │   └── googleplaystore_user_reviews.csv
│   └── processed/
│       ├── reviews_clean/
│       ├── classification_results/
│       └── lda_topics/
├── ingestion/
│   └── producer.py
├── spark/
│   ├── 01_dataframe.py
│   ├── 02_sentiment_analysis.py
│   ├── 03_spark_sql.py
│   ├── 04_mllib_tfidf.py
│   ├── 05_classification.py
│   ├── 06_lda_topics.py
│   ├── 07_export_clean_data.py
│   ├── 08_export_classification.py
│   └── 09_export_lda_topics.py
├── datalake/
│   ├── kafka_to_bronze.py
│   ├── bronze_to_silver_hudi.py
│   ├── silver_to_gold_hudi.py
│   ├── classification_to_gold_hudi.py
│   ├── lda_topics_to_gold_hudi.py
│   └── verify_datalake.py
├── jars/
├── docker-compose.yml
├── requirements.txt
├── .gitignore
└── README.md
```

## 8. Ingestion des données avec Kafka

### Prérequis

- Docker Desktop
- Python
- Docker Compose
- Image Docker `local-pyspark:3.5.1` pour les traitements Spark

### 1. Démarrer les services

```powershell
docker compose up -d
```

### 2. Créer le topic Kafka

```powershell
docker exec avis-kafka /opt/kafka/bin/kafka-topics.sh --create --topic avis_apps --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
```

### 3. Installer les dépendances

```powershell
python -m pip install -r requirements.txt
```

### 4. Lancer le producteur

```powershell
python ingestion/producer.py
```

Le producteur envoie les avis du fichier CSV vers le topic Kafka `avis_apps`.

## 9. Data Lake et Lakehouse avec Apache Hudi

Le Data Lake est organisé en trois couches :

- **Bronze** : données brutes provenant de Kafka.
- **Silver** : données nettoyées et stockées avec Apache Hudi.
- **Gold** : données agrégées et résultats analytiques.

### Configuration MinIO

- Console : `http://localhost:9001`
- Bucket : `datalake`

### JARs nécessaires

Les traitements Hudi utilisent les bibliothèques suivantes :

- `hudi-spark3.5-bundle_2.12-0.15.0.jar`
- `hadoop-aws-3.3.4.jar`
- `aws-java-sdk-bundle-1.12.262.jar`

### Bronze

```powershell
python datalake/kafka_to_bronze.py
```

Les données brutes sont stockées dans :

`s3a://datalake/bronze/avis_apps/`

### Silver

```powershell
docker run --rm --network avisapplication_default -v "${PWD}:/app" -w /app local-pyspark:3.5.1 spark-submit --jars /app/jars/hudi-spark3.5-bundle_2.12-0.15.0.jar,/app/jars/hadoop-aws-3.3.4.jar,/app/jars/aws-java-sdk-bundle-1.12.262.jar datalake/bronze_to_silver_hudi.py
```

La couche Silver contient les avis nettoyés et stockés dans une table Hudi :

`s3a://datalake/silver/avis_apps_hudi`

### Gold

```powershell
docker run --rm --network avisapplication_default -v "${PWD}:/app" -w /app local-pyspark:3.5.1 spark-submit --jars /app/jars/hudi-spark3.5-bundle_2.12-0.15.0.jar,/app/jars/hadoop-aws-3.3.4.jar,/app/jars/aws-java-sdk-bundle-1.12.262.jar datalake/silver_to_gold_hudi.py
```

Trois tables analytiques sont produites :

- `gold/avis_par_app_et_sentiment`
- `gold/synthese_par_application`
- `gold/moyennes_par_type_avis`

## 10. Traitements Apache Spark et Spark SQL

Cette partie comprend le nettoyage, la transformation et l'analyse des avis.

### 10.1 Nettoyage avec DataFrames

Script : `spark/01_dataframe.py`

- Lecture du fichier CSV.
- Suppression des avis vides ou invalides.
- Préparation des données pour l'analyse.

Résultat :

- Nombre initial d'avis : **64 295**
- Nombre d'avis après nettoyage : **36 779**
- Nombre d'avis exclus : **27 516**

### 10.2 Analyse des sentiments

Script : `spark/02_sentiment_analysis.py`

Répartition des sentiments après nettoyage :

| Sentiment | Nombre | Pourcentage |
|---|---:|---:|
| Positive | 23 550 | 64,03 % |
| Negative | 8 101 | 22,03 % |
| Neutral | 5 128 | 13,94 % |

### 10.3 Analyse avec Spark SQL

Script : `spark/03_spark_sql.py`

Spark SQL permet d'effectuer des requêtes analytiques et de regrouper les avis selon leur sentiment.

Les résultats confirment la répartition obtenue lors de l'analyse précédente.

## 11. Machine Learning avec Spark MLlib

### 11.1 Extraction des caractéristiques avec TF-IDF

Script : `spark/04_mllib_tfidf.py`

Les étapes réalisées :

- Tokenization des avis.
- Suppression des mots vides (StopWordsRemover).
- Transformation avec HashingTF.
- Pondération des termes avec IDF.

Le vecteur final contient 10 000 caractéristiques.

### 11.2 Classification avec Logistic Regression

Script : `spark/05_classification.py`

Un modèle de classification basé sur Logistic Regression est entraîné pour prédire le sentiment des avis.

Configuration :

- Séparation des données : 80 % entraînement / 20 % test.
- Nombre de caractéristiques : 10 000.
- Nombre maximal d'itérations : 20.

Résultats de l'évaluation :

| Métrique | Résultat |
|---|---:|
| Accuracy | 82,64 % |
| F1-score | 82,99 % |
| Données d'entraînement | 29 560 |
| Données de test | 7 219 |

Le modèle permet de prédire automatiquement le sentiment des avis : positif, négatif ou neutre.

### 11.3 Modélisation des sujets avec LDA

Script : `spark/06_lda_topics.py`

L'algorithme LDA (Latent Dirichlet Allocation) est utilisé pour identifier les principaux thèmes abordés dans les avis.

Configuration :

- CountVectorizer avec un vocabulaire maximal de 5 000 termes.
- Nombre de topics : 3.
- Nombre d'itérations : 10.

Les trois thèmes identifiés sont :

- **Topic 0** : jeux, problèmes et demandes de correction.
- **Topic 1** : utilisation des applications, facilité d'utilisation et mises à jour.
- **Topic 2** : appréciations positives et satisfaction des utilisateurs.

## 12. Exportation des résultats et intégration dans Gold

Les résultats de Spark MLlib sont exportés au format Parquet avec compression Snappy.

### 12.1 Exportation des avis nettoyés

Script : `spark/07_export_clean_data.py`

Destination :

`data/processed/reviews_clean`

Nombre d'avis exportés : **36 779**.

### 12.2 Exportation des prédictions

Script : `spark/08_export_classification.py`

Destination :

`data/processed/classification_results`

Nombre de prédictions exportées : **7 219**.

Les données contiennent notamment :

- Le nom de l'application.
- Le texte de l'avis.
- Le sentiment réel.
- Le sentiment prédit.
- Le score de prédiction.
- Les probabilités de classification.

### 12.3 Exportation des topics LDA

Script : `spark/09_export_lda_topics.py`

Destination :

`data/processed/lda_topics`

Nombre de termes exportés : **30**, soit 10 termes pour chacun des 3 topics.

### 12.4 Intégration des prédictions dans Hudi Gold

Script : `datalake/classification_to_gold_hudi.py`

Destination :

`s3a://datalake/gold/classification_results_hudi`

Nombre d'enregistrements relus depuis la table Hudi : **6 823**.

### 12.5 Intégration des topics LDA dans Hudi Gold

Script : `datalake/lda_topics_to_gold_hudi.py`

Destination :

`s3a://datalake/gold/lda_topics_hudi`

Nombre d'enregistrements relus depuis la table Hudi : **30**.

## 13. Vérification du Data Lake

Script : `datalake/verify_datalake.py`

Ce script vérifie l'accessibilité des différentes couches et le nombre d'enregistrements présents dans chaque table.

Résultats de la vérification :

| Couche / Table | Nombre de lignes | État |
|---|---:|---|
| Bronze | 64 295 | OK |
| Silver | 37 427 | OK |
| Gold - Sentiment par application | 2 376 | OK |
| Gold - Synthèse applications | 865 | OK |
| Gold - Moyennes par sentiment | 3 | OK |
| Gold - Classification MLlib | 6 823 | OK |
| Gold - Topics LDA | 30 | OK |

**Résultat : 7 tables sur 7 vérifiées avec succès.**

## 14. Orchestration des traitements avec Apache Airflow — Étudiant 4

### 14.1 Objectif

Apache Airflow est utilisé pour automatiser, planifier et superviser les différentes étapes du pipeline Big Data.

Il permet de coordonner les traitements développés par les différents membres du groupe, depuis l'ingestion des avis jusqu'à la génération des résultats destinés au tableau de bord décisionnel.

L'orchestration repose sur plusieurs DAGs (Directed Acyclic Graphs), chacun correspondant à une étape spécifique du traitement.

### 14.2 Organisation des DAGs

Le pipeline comporte les DAGs suivants :

| DAG | Fonction |
|---|---|
| `avis_apps_01_ingestion_kafka` | Ingestion des avis dans Kafka |
| `avis_apps_02_kafka_vers_bronze` | Transfert des données Kafka vers Bronze |
| `avis_apps_03_bronze_vers_silver` | Nettoyage et intégration dans Silver |
| `avis_apps_04_silver_vers_gold` | Agrégation et alimentation de Gold |
| `avis_apps_05_export_avis_nettoyes` | Exportation des avis nettoyés |
| `avis_apps_06_classification_mllib` | Exécution de la classification MLlib |
| `avis_apps_07_classification_vers_gold` | Intégration des résultats de classification dans Gold |
| `avis_apps_08_topics_lda` | Identification des thèmes avec LDA |
| `avis_apps_09_lda_vers_gold` | Intégration des thèmes LDA dans Gold |
| `avis_apps_10_controle_qualite` | Vérification de la qualité des données |
| `avis_apps_11_export_dashboard` | Préparation des données pour le tableau de bord |

### 14.3 Exécution et supervision

Airflow est exécuté dans un conteneur Docker.

**Démarrage des services :**

```powershell
docker compose up -d
```

**Accès à l'interface Airflow :**

```text
http://localhost:8082
```

L'interface permet de :

- Consulter les DAGs disponibles.
- Déclencher les traitements.
- Suivre l'état d'exécution des tâches.
- Consulter les logs en cas d'erreur.
- Vérifier les exécutions réussies ou échouées.

**Lister les DAGs :**

```powershell
docker exec avis-airflow airflow dags list
docker exec -it avis-airflow airflow users reset-password --username admin     
```

**Déclencher un DAG :**

```powershell
docker exec avis-airflow airflow dags trigger avis_apps_01_ingestion_kafka
```

**Consulter les exécutions d'un DAG :**

```powershell
docker exec avis-airflow airflow dags list-runs -d avis_apps_01_ingestion_kafka -o json
```

Les DAGs sont exécutés successivement afin de respecter les dépendances entre les différentes étapes du pipeline.

### 14.4 Orchestration globale

Un DAG d'orchestration globale, nommé `avis_apps_pipeline_global`, a également été développé à l'aide de `TriggerDagRunOperator`.

Son objectif est de déclencher les DAGs enfants dans l'ordre défini, en attendant la fin de chaque traitement avant de lancer le suivant.

Cette approche permet de représenter le pipeline complet comme une chaîne de traitements dépendants.

En complément, une exécution séquentielle peut être pilotée depuis PowerShell à l'aide de la CLI Airflow, avec vérification de l'état de chaque exécution avant de passer au DAG suivant.

---

## 15. Développement du tableau de bord décisionnel — Étudiant 4

### 15.1 Objectif

Un tableau de bord interactif a été développé avec **Streamlit** et **Plotly** afin de transformer les résultats analytiques du Data Lake en informations facilement exploitables.

Il permet de suivre les sentiments des utilisateurs, de comparer les applications mobiles, d'évaluer le modèle de classification et d'identifier les principaux thèmes présents dans les avis.

Les données utilisées proviennent des exports analytiques générés à partir des tables Gold Hudi et préparés pour la visualisation au format CSV.

### 15.2 Technologies utilisées

- **Streamlit** : création de l'interface web interactive.
- **Python et Pandas** : chargement, nettoyage et manipulation des données.
- **Plotly** : réalisation des graphiques interactifs.
- **Apache Hudi et MinIO** : stockage des résultats analytiques dans la couche Gold.
- **Apache Airflow** : orchestration des traitements et alimentation des exports du tableau de bord.

### 15.3 Organisation du tableau de bord

Le tableau de bord est organisé en plusieurs espaces d'analyse afin de faciliter la navigation.

| Espace | Fonctionnalités |
|---|---|
| Vue d'ensemble | Nombre total d'avis, nombre d'applications, taux d'avis positifs et négatifs |
| Analyse des sentiments | Répartition des sentiments positifs, négatifs et neutres |
| Comparaison des applications | Comparaison des volumes et des proportions de sentiments par application |
| Points forts et vigilance | Identification des applications ayant les meilleurs et les plus faibles soldes de sentiment |
| Classification MLlib | Matrice de confusion, Accuracy, précision, rappel et F1-score |
| Analyse LDA | Visualisation des thèmes et des mots les plus représentatifs |
| Exploration des données | Consultation et téléchargement des tables analytiques au format CSV |

### 15.4 Filtrage interactif des applications

Un système de sélection multiple permet à l'utilisateur de choisir les applications à analyser.

Les fonctionnalités proposées sont :

- Sélectionner plusieurs applications simultanément.
- Rechercher une application par son nom.
- Afficher en priorité les applications sélectionnées dans une liste déroulante.
- Afficher ou masquer la liste des applications sélectionnées.
- Sélectionner toutes les applications ou supprimer la sélection.

Les filtres sont appliqués aux indicateurs et aux visualisations qui disposent d'une dimension application.

### 15.5 Indicateurs et analyses décisionnelles

Le tableau de bord permet notamment de :

- Mesurer la satisfaction globale des utilisateurs.
- Identifier les applications qui concentrent le plus d'avis.
- Comparer les proportions de sentiments entre les applications.
- Détecter les applications présentant une forte proportion d'avis négatifs.
- Évaluer les performances du modèle de classification.
- Interpréter les thèmes identifiés par l'algorithme LDA.

Les graphiques interactifs facilitent l'exploration des résultats et la comparaison des différentes applications.

### 15.6 Organisation des fichiers

La partie visualisation est organisée comme suit :

```text
dashboard/
├── app.py
└── data/
    ├── app_summary/
    ├── sentiment_by_app/
    ├── sentiment_global/
    ├── classification/
    └── lda_topics/
```

Le fichier `app.py` contient le code de l'application Streamlit.

Les dossiers de données contiennent les exports CSV utilisés pour construire les indicateurs et les graphiques.

### 15.7 Lancement du tableau de bord

Depuis le répertoire du projet :

**Installation des dépendances :**

```powershell
python -m pip install streamlit pandas plotly
```


L'application est ensuite accessible dans le navigateur à l'adresse :

```text
http://localhost:8501
```

### 15.8 Résultat obtenu

Le tableau de bord constitue une interface de pilotage analytique qui facilite l'exploitation des résultats produits par les traitements Big Data.

Il fournit une vision synthétique et détaillée des avis des utilisateurs, tout en permettant d'explorer les résultats par application et par catégorie de sentiment.

Il complète ainsi la chaîne de traitement en reliant les résultats techniques du Data Lake à leur exploitation décisionnelle.

---


## 16. Conclusion

Ce projet a permis de mettre en place une chaîne de traitement Big Data pour l'analyse des avis des utilisateurs d'applications mobiles.

L'utilisation de Kafka, MinIO, Apache Spark, Spark MLlib et Apache Hudi permet de couvrir l'ingestion, le stockage, le nettoyage, l'analyse et l'intégration des résultats.

Les expériences de classification ont obtenu une Accuracy de 82,64 % et un F1-score de 82,99 %. La modélisation LDA a également permis d'identifier trois thèmes principaux dans les avis.

Les résultats sont disponibles dans les tables Gold du Data Lake et peuvent servir de base à une future visualisation et à une analyse décisionnelle.

---

**Projet IL-12 — Analyse des avis sur les applications mobiles.**

Ingénierie Logicielle (IL) — Sujet IL-12.
