from pyspark.sql import SparkSession
from pyspark.sql import functions as F

SILVER_HUDI_PATH = "s3a://datalake/silver/avis_apps_hudi"
GOLD_BY_TYPE_PATH = "s3a://datalake/gold/avis_par_app_et_sentiment"
GOLD_BY_APP_PATH = "s3a://datalake/gold/synthese_par_application"
GOLD_GLOBAL_SENTIMENT_PATH = "s3a://datalake/gold/moyennes_par_type_avis"


def create_spark_session() -> SparkSession:
    return (
        SparkSession.builder.appName("AvisApps-SilverToGold-Hudi")
        .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer")
        .config("spark.sql.extensions", "org.apache.spark.sql.hudi.HoodieSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.hudi.catalog.HoodieCatalog")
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

    df_silver = spark.read.format("hudi").load(SILVER_HUDI_PATH)

    # Enrichissement : version + métriques de longueur de texte pour les moyennes
    df_enriched = (
        df_silver.withColumn("app_version", F.lit("latest"))
        .withColumn("review_char_length", F.length(F.col("review_text")))
        .withColumn("review_word_count", F.size(F.split(F.col("review_text"), r"\s+")))
    )
    computed_at = F.current_timestamp()

    # 1. GOLD : Moyennes par Application, Version et Type d'avis (Sentiment)
    df_gold_by_type = (
        df_enriched.groupBy("app_name", "app_version", "sentiment")
        .agg(
            F.count("review_id").alias("review_count"),
            F.round(F.avg("sentiment_polarity"), 4).alias("avg_polarity"),
            F.round(F.avg("sentiment_subjectivity"), 4).alias("avg_subjectivity"),
            F.round(F.avg("review_char_length"), 1).alias("avg_char_length"),
            F.round(F.avg("review_word_count"), 1).alias("avg_word_count"),
        )
        .withColumn(
            "gold_record_id",
            F.sha2(F.concat_ws("||", F.col("app_name"), F.col("app_version"), F.col("sentiment")), 256),
        )
        .withColumn("updated_at", computed_at)
    )

    hudi_opts_by_type = {
        "hoodie.table.name": "avis_gold_par_app_version_sentiment",
        "hoodie.datasource.write.table.type": "COPY_ON_WRITE",
        "hoodie.datasource.write.operation": "upsert",
        "hoodie.datasource.write.recordkey.field": "gold_record_id",
        "hoodie.datasource.write.partitionpath.field": "sentiment",
        "hoodie.datasource.write.precombine.field": "updated_at",
        "hoodie.datasource.write.hive_style_partitioning": "true",
        "hoodie.upsert.shuffle.parallelism": "4",
        "hoodie.insert.shuffle.parallelism": "4",
    }
    df_gold_by_type.write.format("hudi").options(**hudi_opts_by_type).mode("overwrite").save(GOLD_BY_TYPE_PATH)

    # 2. GOLD : Moyennes et KPI globaux par Application et Version
    df_gold_by_app = (
        df_enriched.groupBy("app_name", "app_version")
        .agg(
            F.count("review_id").alias("total_reviews"),
            F.sum(F.when(F.col("sentiment") == "Positive", 1).otherwise(0)).alias("positive_count"),
            F.sum(F.when(F.col("sentiment") == "Negative", 1).otherwise(0)).alias("negative_count"),
            F.sum(F.when(F.col("sentiment") == "Neutral", 1).otherwise(0)).alias("neutral_count"),
            F.round(F.avg("sentiment_polarity"), 4).alias("avg_polarity"),
            F.round(F.avg("sentiment_subjectivity"), 4).alias("avg_subjectivity"),
            F.round(F.avg("review_word_count"), 1).alias("avg_word_count"),
        )
        .withColumn("positive_ratio_pct", F.round((F.col("positive_count") / F.col("total_reviews")) * 100, 2))
        .withColumn("app_version_id", F.sha2(F.concat_ws("||", F.col("app_name"), F.col("app_version")), 256))
        .withColumn("updated_at", computed_at)
    )

    hudi_opts_by_app = {
        "hoodie.table.name": "avis_gold_synthese_application",
        "hoodie.datasource.write.table.type": "COPY_ON_WRITE",
        "hoodie.datasource.write.operation": "upsert",
        "hoodie.datasource.write.recordkey.field": "app_version_id",
        "hoodie.datasource.write.precombine.field": "updated_at",
        "hoodie.upsert.shuffle.parallelism": "4",
        "hoodie.insert.shuffle.parallelism": "4",
    }
    df_gold_by_app.write.format("hudi").options(**hudi_opts_by_app).mode("overwrite").save(GOLD_BY_APP_PATH)

    # 3. GOLD : Moyennes globales par Type d'avis (Sentiment)
    df_gold_sentiment = (
        df_enriched.groupBy("sentiment")
        .agg(
            F.count("review_id").alias("total_reviews"),
            F.round(F.avg("sentiment_polarity"), 4).alias("avg_polarity"),
            F.round(F.avg("sentiment_subjectivity"), 4).alias("avg_subjectivity"),
            F.round(F.avg("review_char_length"), 1).alias("avg_char_length"),
            F.round(F.avg("review_word_count"), 1).alias("avg_word_count"),
        )
        .withColumn("updated_at", computed_at)
    )

    hudi_opts_sentiment = {
        "hoodie.table.name": "avis_gold_moyennes_type_avis",
        "hoodie.datasource.write.table.type": "COPY_ON_WRITE",
        "hoodie.datasource.write.operation": "upsert",
        "hoodie.datasource.write.recordkey.field": "sentiment",
        "hoodie.datasource.write.precombine.field": "updated_at",
        "hoodie.upsert.shuffle.parallelism": "2",
        "hoodie.insert.shuffle.parallelism": "2",
    }
    df_gold_sentiment.write.format("hudi").options(**hudi_opts_sentiment).mode("overwrite").save(GOLD_GLOBAL_SENTIMENT_PATH)

    print("\n--- Moyennes globales par type d'avis ---")
    spark.read.format("hudi").load(GOLD_GLOBAL_SENTIMENT_PATH).select(
        "sentiment", "total_reviews", "avg_polarity", "avg_subjectivity", "avg_char_length", "avg_word_count"
    ).show(truncate=False)

    print("--- Top 10 Applications (moyennes de polarité, subjectivité et longueur) ---")
    spark.read.format("hudi").load(GOLD_BY_APP_PATH).select(
        "app_name", "app_version", "total_reviews", "positive_ratio_pct", "avg_polarity", "avg_subjectivity", "avg_word_count"
    ).orderBy(F.desc("total_reviews")).show(10, truncate=False)

    spark.stop()


if __name__ == "__main__":
    main()
