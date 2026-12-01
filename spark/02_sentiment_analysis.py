from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lower, trim, count, round

# 1. Create Spark session
spark = SparkSession.builder \
    .appName("SentimentAnalysis") \
    .getOrCreate()

# 2. Read the dataset
df = spark.read.csv(
    "/app/data/raw/googleplaystore_user_reviews.csv",
    header=True,
    inferSchema=True
)

# 3. Count raw reviews
total_raw = df.count()

# 4. Clean the data
clean_df = df.filter(
    col("Translated_Review").isNotNull() &
    (lower(trim(col("Translated_Review"))) != "nan") &
    lower(trim(col("Sentiment"))).isin("positive", "negative", "neutral")
)

total_clean = clean_df.count()

# 5. Display cleaning results
print("===== DATA CLEANING =====")
print("Total reviews before cleaning:", total_raw)
print("Total reviews after cleaning:", total_clean)
print("Removed reviews:", total_raw - total_clean)

# 6. Analyze sentiment distribution
sentiment_counts = clean_df.groupBy("Sentiment") \
    .agg(count("*").alias("Total")) \
    .orderBy(col("Total").desc())

# 7. Calculate percentages
sentiment_counts = sentiment_counts.withColumn(
    "Percentage",
    round(col("Total") / total_clean * 100, 2)
)

# 8. Display results
print("===== SENTIMENT DISTRIBUTION =====")
sentiment_counts.show()

# Stop Spark
spark.stop()