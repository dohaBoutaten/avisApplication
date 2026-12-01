
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lower, trim

# 1. Create Spark session
spark = SparkSession.builder \
    .appName("Export_Clean_Data") \
    .getOrCreate()

# 2. Load raw dataset
df = spark.read.csv(
    "/app/data/raw/googleplaystore_user_reviews.csv",
    header=True,
    inferSchema=True
)

# 3. Clean data
df_clean = df.filter(
    col("Translated_Review").isNotNull()
    & col("Sentiment").isin("Positive", "Negative", "Neutral")
)

df_clean = df_clean.filter(
    trim(col("Translated_Review")) != ""
)

df_clean = df_clean.filter(
    lower(trim(col("Translated_Review"))) != "nan"
)

# 4. Save cleaned data in Parquet format
output_path = "/app/data/processed/reviews_clean"

df_clean.write \
    .mode("overwrite") \
    .parquet(output_path)

print("Nombre de reviews exportees :", df_clean.count())
print("Fichier Parquet sauvegarde dans :", output_path)

spark.stop()
