
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

INPUT_PATH = "/app/data/processed/classification_results"

OUTPUT_PATH = "s3a://datalake/gold/classification_results_hudi"


def main():
    spark = (
        SparkSession.builder
        .appName("Classification-To-Gold-Hudi")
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

    spark.sparkContext.setLogLevel("WARN")

    # 1. Lire les resultats de classification
    df = spark.read.parquet(INPUT_PATH)

    # 2. Preparer les donnees
    df_gold = (
        df.select(
            F.col("App").alias("app_name"),
            F.col("Translated_Review").alias("review_text"),
            F.col("Sentiment").alias("actual_sentiment"),
            F.col("predicted_sentiment"),
            F.col("prediction").cast("int").alias("prediction_index")
        )
        .withColumn(
            "classification_id",
            F.sha2(
                F.concat_ws(
                    "||",
                    F.col("app_name"),
                    F.col("review_text"),
                    F.col("actual_sentiment"),
                    F.col("predicted_sentiment")
                ),
                256
            )
        )
        .withColumn("processed_at", F.current_timestamp())
    )

    print("Nombre de predictions :", df_gold.count())

    # 3. Configuration Hudi
    hudi_options = {
        "hoodie.table.name": "avis_gold_classification",
        "hoodie.datasource.write.table.type": "COPY_ON_WRITE",
        "hoodie.datasource.write.operation": "upsert",
        "hoodie.datasource.write.recordkey.field": "classification_id",
        "hoodie.datasource.write.partitionpath.field": "predicted_sentiment",
        "hoodie.datasource.write.precombine.field": "processed_at",
        "hoodie.datasource.write.hive_style_partitioning": "true",
        "hoodie.upsert.shuffle.parallelism": "2",
        "hoodie.insert.shuffle.parallelism": "2"
    }

    # 4. Enregistrer dans Gold
    (
        df_gold.write
        .format("hudi")
        .options(**hudi_options)
        .mode("append")
        .save(OUTPUT_PATH)
    )

    # 5. Verifier les resultats
    result = spark.read.format("hudi").load(OUTPUT_PATH)

    print("\n--- Classification dans Gold ---")
    print("Nombre de predictions enregistrees :", result.count())

    result.groupBy("predicted_sentiment").count().show()

    result.select(
        "app_name",
        "actual_sentiment",
        "predicted_sentiment"
    ).show(10, truncate=False)

    spark.stop()


if __name__ == "__main__":
    main()
