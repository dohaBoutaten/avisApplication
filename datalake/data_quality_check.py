"""Contrôles bloquants de qualité sur les tables Bronze, Silver et Gold Hudi."""
from pyspark.sql import SparkSession, functions as F

PATHS = {
    "bronze": "s3a://datalake/bronze/avis_apps",
    "silver": "s3a://datalake/silver/avis_apps_hudi",
    "gold_app_sentiment": "s3a://datalake/gold/avis_par_app_et_sentiment",
    "gold_app_summary": "s3a://datalake/gold/synthese_par_application",
    "gold_sentiment": "s3a://datalake/gold/moyennes_par_type_avis",
    "gold_classification": "s3a://datalake/gold/classification_results_hudi",
    "gold_lda": "s3a://datalake/gold/lda_topics_hudi",
}


def create_spark():
    return (SparkSession.builder.appName("AvisApps-DataQuality")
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


def main():
    spark = create_spark()
    spark.sparkContext.setLogLevel("ERROR")
    failures, report = [], []

    for name, path in PATHS.items():
        try:
            df = spark.read.option("recursiveFileLookup", "true").json(path) if name == "bronze" else spark.read.format("hudi").load(path)
            count = df.count()
            if count <= 0:
                failures.append(f"{name}: table vide")
            if name == "silver":
                required = ["review_id", "app_name", "review_text", "sentiment"]
                missing = [c for c in required if c not in df.columns]
                if missing:
                    failures.append(f"silver: colonnes manquantes {missing}")
                else:
                    nulls = df.filter(F.col("review_id").isNull() | F.col("app_name").isNull() | F.col("review_text").isNull()).count()
                    if nulls:
                        failures.append(f"silver: {nulls} lignes avec champs obligatoires NULL")
                    invalid = df.filter(~F.col("sentiment").isin("Positive", "Negative", "Neutral", "Unknown")).count()
                    if invalid:
                        failures.append(f"silver: {invalid} sentiments inattendus")
            report.append((name, count, "OK" if count > 0 else "VIDE"))
        except Exception as exc:
            failures.append(f"{name}: lecture impossible ({str(exc)[:180]})")
            report.append((name, 0, "ERREUR"))

    print("\n===== RAPPORT QUALITÉ DATA LAKE =====")
    for name, count, status in report:
        print(f"[{status}] {name}: {count} lignes")
    print(f"Tables vérifiées: {len(report)} / {len(PATHS)}")

    spark.stop()
    if failures:
        raise RuntimeError("Échec des contrôles qualité:\n- " + "\n- ".join(failures))
    print("Tous les contrôles qualité sont réussis.")


if __name__ == "__main__":
    main()
