
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lower, trim
from pyspark.ml import Pipeline
from pyspark.ml.feature import Tokenizer, StopWordsRemover, HashingTF, IDF, StringIndexer, IndexToString
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import MulticlassClassificationEvaluator

# 1. Creation de la session Spark
spark = SparkSession.builder \
    .appName("SentimentClassification") \
    .getOrCreate()

# 2. Chargement du dataset
df = spark.read.csv(
    "/app/data/raw/googleplaystore_user_reviews.csv",
    header=True,
    inferSchema=True
)

# 3. Nettoyage des donnees
clean_df = df.filter(
    col("Translated_Review").isNotNull() &
    col("Sentiment").isin("Positive", "Negative", "Neutral") &
    (trim(col("Translated_Review")) != "") &
    (lower(trim(col("Translated_Review"))) != "nan")
)

print("Nombre de reviews propres :", clean_df.count())

# 4. Division des donnees : 80% train et 20% test
train_df, test_df = clean_df.randomSplit([0.8, 0.2], seed=42)

print("Nombre de reviews pour training :", train_df.count())
print("Nombre de reviews pour testing :", test_df.count())

# 5. Preparation du texte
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

# 6. Transformation des sentiments en valeurs numeriques
labelIndexer = StringIndexer(
    inputCol="Sentiment",
    outputCol="label"
)

# 7. Creation du modele Logistic Regression
lr = LogisticRegression(
    featuresCol="features",
    labelCol="label",
    maxIter=20
)

# 8. Pipeline MLlib
pipeline = Pipeline(stages=[
    tokenizer,
    remover,
    hashingTF,
    idf,
    labelIndexer,
    lr
])

# 9. Entrainement du modele
model = pipeline.fit(train_df)

print("Modele entraine avec succes !")

# 10. Predictions sur les donnees de test
predictions = model.transform(test_df)

# 11. Evaluation du modele
accuracy_evaluator = MulticlassClassificationEvaluator(
    labelCol="label",
    predictionCol="prediction",
    metricName="accuracy"
)

f1_evaluator = MulticlassClassificationEvaluator(
    labelCol="label",
    predictionCol="prediction",
    metricName="f1"
)

accuracy = accuracy_evaluator.evaluate(predictions)
f1 = f1_evaluator.evaluate(predictions)

print("Accuracy :", round(accuracy, 4))
print("F1-score :", round(f1, 4))

# 12. Conversion des predictions numeriques en sentiments
label_model = model.stages[4]

converter = IndexToString(
    inputCol="prediction",
    outputCol="predicted_sentiment",
    labels=label_model.labels
)

predictions = converter.transform(predictions)

# 13. Affichage des resultats
predictions.select(
    "Translated_Review",
    "Sentiment",
    "predicted_sentiment"
).show(10, truncate=60)

spark.stop()
