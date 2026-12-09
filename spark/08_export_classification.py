
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lower, trim
from pyspark.ml import Pipeline
from pyspark.ml.feature import (
    Tokenizer, StopWordsRemover, HashingTF, IDF,
    StringIndexer, IndexToString
)
from pyspark.ml.classification import LogisticRegression

spark = SparkSession.builder \
    .appName("Export_Classification_Results") \
    .getOrCreate()

# 1. Charger les donnees
df = spark.read.csv(
    "/app/data/raw/googleplaystore_user_reviews.csv",
    header=True,
    inferSchema=True
)

# 2. Nettoyer les donnees
df_clean = df.filter(
    col("Translated_Review").isNotNull()
    & col("Sentiment").isin("Positive", "Negative", "Neutral")
)

df_clean = df_clean.filter(
    (trim(col("Translated_Review")) != "")
    & (lower(trim(col("Translated_Review"))) != "nan")
)

# 3. Preparation du texte
tokenizer = Tokenizer(
    inputCol="Translated_Review",
    outputCol="words"
)

remover = StopWordsRemover(
    inputCol="words",
    outputCol="filtered_words"
)

hashingTF = HashingTF(
    inputCol="filtered_words",
    outputCol="raw_features",
    numFeatures=10000
)

idf = IDF(
    inputCol="raw_features",
    outputCol="features"
)

indexer = StringIndexer(
    inputCol="Sentiment",
    outputCol="label"
)

lr = LogisticRegression(
    featuresCol="features",
    labelCol="label",
    maxIter=20
)

pipeline = Pipeline(stages=[
    tokenizer,
    remover,
    hashingTF,
    idf,
    indexer,
    lr
])

# 4. Entrainement et prediction
train, test = df_clean.randomSplit([0.8, 0.2], seed=42)

model = pipeline.fit(train)
predictions = model.transform(test)

# 5. Convertir les predictions numeriques en sentiments
label_model = model.stages[4]

converter = IndexToString(
    inputCol="prediction",
    outputCol="predicted_sentiment",
    labels=label_model.labels
)

predictions = converter.transform(predictions)

# 6. Selectionner les resultats
results = predictions.select(
    "App",
    "Translated_Review",
    "Sentiment",
    "predicted_sentiment",
    "prediction",
    "probability"
)

# 7. Exporter en Parquet
output_path = "/app/data/processed/classification_results"

results.write \
    .mode("overwrite") \
    .parquet(output_path)

print("Nombre de predictions exportees :", results.count())
print("Resultats sauvegardes dans :", output_path)

results.select(
    "Sentiment",
    "predicted_sentiment"
).show(10, truncate=False)

spark.stop()
