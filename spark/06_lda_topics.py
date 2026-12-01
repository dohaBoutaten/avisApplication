
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lower, trim
from pyspark.ml.feature import Tokenizer, StopWordsRemover, CountVectorizer
from pyspark.ml.clustering import LDA

# 1. Spark session
spark = SparkSession.builder \
    .appName("LDA_TopicModeling") \
    .getOrCreate()

# 2. Load dataset
df = spark.read.csv(
    "/app/data/raw/googleplaystore_user_reviews.csv",
    header=True,
    inferSchema=True
)

# 3. Clean data
df = df.filter(
    col("Translated_Review").isNotNull()
    & col("Sentiment").isin("Positive", "Negative", "Neutral")
)

df = df.filter(
    trim(col("Translated_Review")) != ""
)

df = df.filter(
    lower(trim(col("Translated_Review"))) != "nan"
)

print("Nombre de reviews :", df.count())

# 4. Tokenization
tokenizer = Tokenizer(
    inputCol="Translated_Review",
    outputCol="words"
)

df = tokenizer.transform(df)

# 5. Remove stop words
stopwords = StopWordsRemover(
    inputCol="words",
    outputCol="filtered_words"
)

df = stopwords.transform(df)

# 6. Convert words into numerical vectors
vectorizer = CountVectorizer(
    inputCol="filtered_words",
    outputCol="features",
    vocabSize=5000,
    minDF=5
)

cv_model = vectorizer.fit(df)
df = cv_model.transform(df)

# 7. Train LDA model
lda = LDA(
    k=3,
    maxIter=10,
    featuresCol="features",
    seed=42
)

model = lda.fit(df)

# 8. Extract topics
topics = model.describeTopics(maxTermsPerTopic=10)
vocabulary = cv_model.vocabulary

print("\n========== LDA TOPICS ==========")

for row in topics.collect():
    topic_id = row["topic"]
    term_indices = row["termIndices"]
    term_weights = row["termWeights"]

    print(f"\nTopic {topic_id} :")

    for index, weight in zip(term_indices, term_weights):
        print(f"  {vocabulary[index]} ({weight:.4f})")

print("\nLDA termine avec succes !")

spark.stop()
