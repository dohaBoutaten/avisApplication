from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType

BRONZE_PATH = "s3a://datalake/bronze/avis_apps/ingestion_date=*/*.jsonl"
SILVER_HUDI_PATH = "s3a://datalake/silver/avis_apps_hudi"
HUDI_TABLE_NAME = "avis_apps_silver"


def create_spark_session() -> SparkSession:
    return (
        SparkSession.builder.appName("AvisApps-BronzeToSilver-Hudi")
        # Configuration Apache Hudi
        .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer")
        .config("spark.sql.extensions", "org.apache.spark.sql.hudi.HoodieSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.hudi.catalog.HoodieCatalog")
        # Configuration MinIO (S3A) - utilise le nom du service Docker 'minio'
        .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000")
        .config("spark.hadoop.fs.s3a.access.key", "admin")
        .config("spark.hadoop.fs.s3a.secret.key", "password123")
        .config("spark.hadoop.fs.s3a.path.style.access", "true")
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
        .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
        .getOrCreate()
    )


def main():
    spark = create_spark_session()
    spark.sparkContext.setLogLevel("WARN")

    print(f"Lecture des données brutes depuis : {BRONZE_PATH}")
    df_bronze = spark.read.json(BRONZE_PATH)
    total_bronze = df_bronze.count()
    print(f"Total lignes lues en Bronze : {total_bronze}")

    # 1. Nettoyage et typage strict
    df_clean = (
        df_bronze.withColumn("app_name", F.trim(F.col("App")))
        .withColumn("review_text", F.trim(F.col("Translated_Review")))
        .withColumn(
            "sentiment",
            F.when(
                F.col("Sentiment").isNull() | (F.lower(F.trim(F.col("Sentiment"))) == "nan"),
                F.lit("Unknown"),
            ).otherwise(F.initcap(F.trim(F.col("Sentiment")))),
        )
        .withColumn(
            "sentiment_polarity",
            F.when(
                F.lower(F.trim(F.col("Sentiment_Polarity").cast("string"))) == "nan",
                F.lit(None),
            ).otherwise(F.col("Sentiment_Polarity").cast(DoubleType())),
        )
        .withColumn(
            "sentiment_subjectivity",
            F.when(
                F.lower(F.trim(F.col("Sentiment_Subjectivity").cast("string"))) == "nan",
                F.lit(None),
            ).otherwise(F.col("Sentiment_Subjectivity").cast(DoubleType())),
        )
        # Filtrer les avis vides ou 'nan'
        .filter(
            F.col("app_name").isNotNull()
            & (F.col("app_name") != "")
            & F.col("review_text").isNotNull()
            & (F.col("review_text") != "")
            & (F.lower(F.col("review_text")) != "nan")
        )
    )

    # 2. Génération de la clé primaire déterministe pour Hudi
    df_silver = (
        df_clean.withColumn(
            "review_id",
            F.sha2(
                F.concat_ws(
                    "||",
                    F.col("app_name"),
                    F.col("review_text"),
                    F.col("sentiment"),
                    F.coalesce(F.col("sentiment_polarity").cast("string"), F.lit("")),
                    F.coalesce(F.col("sentiment_subjectivity").cast("string"), F.lit("")),
                ),
                256,
            ),
        )
        .withColumn("ingestion_timestamp", F.col("_ingestion_timestamp"))
        .select(
            "review_id",
            "app_name",
            "review_text",
            "sentiment",
            "sentiment_polarity",
            "sentiment_subjectivity",
            "ingestion_timestamp",
        )
        .dropDuplicates(["review_id"])
    )

    total_silver = df_silver.count()
    print(f"Total avis valides après nettoyage Silver : {total_silver} (supprimés : {total_bronze - total_silver})")

    # 3. Options Apache Hudi (Copy-On-Write + Upsert)
    hudi_options = {
        "hoodie.table.name": HUDI_TABLE_NAME,
        "hoodie.datasource.write.table.type": "COPY_ON_WRITE",
        "hoodie.datasource.write.operation": "upsert",
        "hoodie.datasource.write.recordkey.field": "review_id",
        "hoodie.datasource.write.partitionpath.field": "sentiment",
        "hoodie.datasource.write.precombine.field": "ingestion_timestamp",
        "hoodie.datasource.write.hive_style_partitioning": "true",
        "hoodie.upsert.shuffle.parallelism": "4",
        "hoodie.insert.shuffle.parallelism": "4",
    }

    print(f"Écriture de la table Apache Hudi dans : {SILVER_HUDI_PATH}")
    (
        df_silver.write.format("hudi")
        .options(**hudi_options)
        .mode("overwrite")
        .save(SILVER_HUDI_PATH)
    )

    # 4. Vérification de relecture via Hudi
    df_verify = spark.read.format("hudi").load(SILVER_HUDI_PATH)
    print(f"Vérification lecture table Hudi Silver : {df_verify.count()} enregistrements.")
    df_verify.groupBy("sentiment").count().show()

    spark.stop()


if __name__ == "__main__":
    main()
