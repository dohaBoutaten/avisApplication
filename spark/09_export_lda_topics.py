
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, IntegerType, StringType, DoubleType
from pyspark.ml.feature import Tokenizer, StopWordsRemover, CountVectorizer
from pyspark.ml.clustering import LDA
from pyspark.sql.functions import col, lower, trim

# 1. Create Spark session
spark = SparkSession.builder \
    .appName("Export LDA Topics") \
    .getOrCreate()

# 2. Read original dataset
df = spark.read.csv(
    "/app/data/raw/googleplaystore_user_reviews.csv",
    header=True,
    inferSchema=True
)

# 3. Clean data
df = df.filter(
    col("Translated_Review").isNotNull() &
    col("Sentiment").isin("Positive", "Negative", "Neutral")
)

df = df.withColumn(
    "Translated_Review",
    trim(col("Translated_Review"))
)

df = df.filter(
    (col("Translated_Review") != "") &
    (lower(col("Translated_Review")) != "nan")
)

print("Nombre de reviews propres :", df.count())

# 4. Tokenization
tokenizer = Tokenizer(
    inputCol="Translated_Review",
    outputCol="words"
)
words_df = tokenizer.transform(df)

# 5. Remove stop words
remover = StopWordsRemover(
    inputCol="words",
    outputCol="filtered_words"
)
filtered_df = remover.transform(words_df)

# 6. Convert words into vectors
cv = CountVectorizer(
    inputCol="filtered_words",
    outputCol="features",
    vocabSize=5000,
    minDF=5
)

cv_model = cv.fit(filtered_df)
vectorized_df = cv_model.transform(filtered_df)

# 7. Train LDA model
lda = LDA(
    k=3,
    maxIter=10,
    seed=42
)

lda_model = lda.fit(vectorized_df)

# 8. Extract topics
topics = lda_model.describeTopics(maxTermsPerTopic=10).collect()
vocabulary = cv_model.vocabulary

# 9. Prepare topic results
results = []

for topic in topics:
    topic_id = int(topic["topic"])
    term_indices = topic["termIndices"]
    term_weights = topic["termWeights"]

    for index, weight in zip(term_indices, term_weights):
        results.append((
            topic_id,
            vocabulary[index],
            float(weight)
        ))

# 10. Create output DataFrame
schema = StructType([
    StructField("topic_id", IntegerType(), False),
    StructField("term", StringType(), False),
    StructField("weight", DoubleType(), False)
])

topics_df = spark.createDataFrame(results, schema)

# 11. Export results to Parquet
output_path = "/app/data/processed/lda_topics"

topics_df.write.mode("overwrite").parquet(output_path)

print("Nombre de termes exportes :", topics_df.count())
print("Resultats sauvegardes dans :", output_path)

# 12. Stop Spark
spark.stop()
