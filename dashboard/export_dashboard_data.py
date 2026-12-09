"""Exporte des vues CSV légères depuis Gold Hudi pour Streamlit."""
from pyspark.sql import SparkSession

TABLES = {
    "sentiment_by_app": "s3a://datalake/gold/avis_par_app_et_sentiment",
    "app_summary": "s3a://datalake/gold/synthese_par_application",
    "sentiment_global": "s3a://datalake/gold/moyennes_par_type_avis",
    "classification": "s3a://datalake/gold/classification_results_hudi",
    "lda_topics": "s3a://datalake/gold/lda_topics_hudi",
}

spark = (SparkSession.builder.appName("AvisApps-Dashboard-Export")
    .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer")
    .config("spark.sql.extensions", "org.apache.spark.sql.hudi.HoodieSparkSessionExtension")
    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.hudi.catalog.HoodieCatalog")
    .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000")
    .config("spark.hadoop.fs.s3a.access.key", "admin")
    .config("spark.hadoop.fs.s3a.secret.key", "password123")
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
    .getOrCreate())
spark.sparkContext.setLogLevel("WARN")

for name, source in TABLES.items():
    print(f"Export de {name} depuis {source}")
    df = spark.read.format("hudi").load(source)
    target = f"/app/dashboard/data/{name}"
    (df.coalesce(1).write.mode("overwrite").option("header", "true").option("escape", '"').csv(target))
    print(f"{df.count()} lignes exportées vers {target}")

spark.stop()
