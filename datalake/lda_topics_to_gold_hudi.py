
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

INPUT_PATH = "/app/data/processed/lda_topics"
OUTPUT_PATH = "s3a://datalake/gold/lda_topics_hudi"


def main():
    spark = (
        SparkSession.builder
        .appName("LDA-Topics-To-Gold-Hudi")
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

    # 1. Lire les topics LDA
    df = spark.read.parquet(INPUT_PATH)

    # 2. Preparer les donnees
    df_gold = (
        df.select(
            F.col("topic_id").cast("int"),
            F.col("term"),
            F.col("weight").cast("double")
        )
        .withColumn(
            "topic_term_id",
            F.sha2(
                F.concat_ws(
                    "||",
                    F.col("topic_id").cast("string"),
                    F.col("term")
                ),
                256
            )
        )
        .withColumn("processed_at", F.current_timestamp())
    )

    print("Nombre de termes LDA :", df_gold.count())

    # 3. Configuration Hudi
    hudi_options = {
        "hoodie.table.name": "avis_gold_lda_topics",
        "hoodie.datasource.write.table.type": "COPY_ON_WRITE",
        "hoodie.datasource.write.operation": "upsert",
        "hoodie.datasource.write.recordkey.field": "topic_term_id",
        "hoodie.datasource.write.precombine.field": "processed_at",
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

    print("\n--- Topics LDA dans Gold ---")
    print("Nombre de termes enregistres :", result.count())

    result.groupBy("topic_id").count().orderBy("topic_id").show()

    result.orderBy("topic_id", F.desc("weight")).show(30, truncate=False)

    spark.stop()


if __name__ == "__main__":
    main()
