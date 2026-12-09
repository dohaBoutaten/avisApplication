from pyspark.sql import SparkSession

# 1. Create Spark session
spark = SparkSession.builder \
    .appName("SparkSQLAnalysis") \
    .getOrCreate()

# 2. Read dataset
df = spark.read.csv(
    "/app/data/raw/googleplaystore_user_reviews.csv",
    header=True,
    inferSchema=True
)

# 3. Clean the data
clean_df = df.filter("""
    Translated_Review IS NOT NULL
    AND lower(trim(Translated_Review)) != 'nan'
    AND lower(Sentiment) IN ('positive', 'negative', 'neutral')
""")

# 4. Create a temporary SQL table
clean_df.createOrReplaceTempView("reviews")

# 5. Execute SQL query
result = spark.sql("""
    SELECT Sentiment, COUNT(*) AS Total
    FROM reviews
    GROUP BY Sentiment
    ORDER BY Total DESC
""")

# 6. Display results
print("===== SPARK SQL: SENTIMENT ANALYSIS =====")
result.show()

# 7. Stop Spark
spark.stop()