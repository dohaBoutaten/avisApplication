
from pyspark.sql import SparkSession

PATHS = {
    "BRONZE": "s3a://datalake/bronze/avis_apps",
    "SILVER": "s3a://datalake/silver/avis_apps_hudi",
    "GOLD - Sentiment par application": "s3a://datalake/gold/avis_par_app_et_sentiment",
    "GOLD - Synthese applications": "s3a://datalake/gold/synthese_par_application",
    "GOLD - Moyennes par sentiment": "s3a://datalake/gold/moyennes_par_type_avis",
    "GOLD - Classification MLlib": "s3a://datalake/gold/classification_results_hudi",
    "GOLD - Topics LDA": "s3a://datalake/gold/lda_topics_hudi"
}


def main():
    spark = (
        SparkSession.builder
        .appName("Verify-DataLake")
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

    spark.sparkContext.setLogLevel("ERROR")

    print("\n========== VERIFICATION DU DATA LAKE ==========\n")

    for name, path in PATHS.items():
        try:
            df = (
                spark.read.json(path)
                if name == "BRONZE"
                else spark.read.format("hudi").load(path)
            )

            count = df.count()
            print(f"[OK] {name} : {count} lignes")

        except Exception as e:
            print(f"[ERREUR] {name} : {str(e)[:300]}")

    print("\n========== FIN DE VERIFICATION ==========")

    spark.stop()


if __name__ == "__main__":
    main()
