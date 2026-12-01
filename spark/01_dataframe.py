from pyspark.sql import SparkSession

# 1. Create Spark session
spark = SparkSession.builder \
    .appName("GooglePlayReviewsAnalysis") \
    .getOrCreate()

# 2. Read the CSV dataset
df = spark.read.csv(
    "/app/data/raw/googleplaystore_user_reviews.csv",
    header=True,
    inferSchema=True
)

# 3. Display dataset structure
print("===== DATASET SCHEMA =====")
df.printSchema()

# 4. Display first 5 rows
print("===== FIRST 5 REVIEWS =====")
df.show(5, truncate=False)

# 5. Count total reviews
print("===== TOTAL REVIEWS =====")
print("Number of reviews:", df.count())

# Stop Spark
spark.stop()