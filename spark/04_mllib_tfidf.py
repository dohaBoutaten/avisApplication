from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lower, trim
from pyspark.ml.feature import Tokenizer, StopWordsRemover, HashingTF, IDF

# 1. Create Spark session
spark = SparkSession.builder \
    .appName("TFIDFAnalysis") \
    .getOrCreate()

# 2. Read dataset
df = spark.read.csv(
    "/app/data/raw/googleplaystore_user_reviews.csv",
    header=True,
    inferSchema=True
)

# 3. Clean data
clean_df = df.filter(
    col("Translated_Review").isNotNull() &
    (lower(trim(col("Translated_Review"))) != "nan") &
    lower(trim(col("Sentiment"))).isin("positive", "negative", "neutral")
)

# 4. Tokenize text into words
tokenizer = Tokenizer(
    inputCol="Translated_Review",
    outputCol="words"
)

words_df = tokenizer.transform(clean_df)

# 5. Remove stop words
remover = StopWordsRemover(
    inputCol="words",
    outputCol="filtered_words"
)

filtered_df = remover.transform(words_df)

# 6. Convert words into numerical features (TF)
hashingTF = HashingTF(
    inputCol="filtered_words",
    outputCol="raw_features",
    numFeatures=10000
)

featurized_df = hashingTF.transform(filtered_df)

# 7. Calculate IDF weights
idf = IDF(
    inputCol="raw_features",
    outputCol="features"
)

idf_model = idf.fit(featurized_df)
tfidf_df = idf_model.transform(featurized_df)

# 8. Display results
print("===== TF-IDF RESULTS =====")

tfidf_df.select(
    "Translated_Review",
    "filtered_words",
    "features",
    "Sentiment"
).show(5, truncate=60)

# 9. Stop Spark
spark.stop()