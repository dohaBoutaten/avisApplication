
import csv
import json
import os
from kafka import KafkaProducer

# Configuration Kafka
KAFKA_SERVER = os.getenv("KAFKA_SERVER", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "avis_apps")

# Chemin du dataset
CSV_FILE = "data/raw/googleplaystore_user_reviews.csv"

# Création du producteur
producer = KafkaProducer(
    bootstrap_servers=KAFKA_SERVER,
    value_serializer=lambda value: json.dumps(
        value, ensure_ascii=False
    ).encode("utf-8")
)

# Lecture et envoi des avis
count = 0

try:
    with open(CSV_FILE, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for review in reader:
            producer.send(KAFKA_TOPIC, value=review)
            count += 1

            if count % 1000 == 0:
                print(f"{count} avis envoyés")

    producer.flush()
    print(f"\nTerminé : {count} avis envoyés vers Kafka.")

except Exception as e:
    print("Erreur pendant l'ingestion :", e)

finally:
    producer.close()
