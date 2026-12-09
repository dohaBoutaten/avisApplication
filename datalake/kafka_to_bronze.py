import io
import json
import os
from datetime import datetime, timezone
from kafka import KafkaConsumer
from minio import Minio

KAFKA_SERVER = os.getenv("KAFKA_SERVER", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "avis_apps")

MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "admin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "password123")
BUCKET_NAME = "datalake"


def main():
    print(f"Connexion au topic Kafka : {KAFKA_TOPIC} ({KAFKA_SERVER})")
    consumer = KafkaConsumer(
        KAFKA_TOPIC,
        bootstrap_servers=KAFKA_SERVER,
        auto_offset_reset="earliest",
        enable_auto_commit=False,
        group_id=None,
        consumer_timeout_ms=15000,
    )

    records = []
    ingestion_ts = datetime.now(timezone.utc).isoformat()

    for message in consumer:
        record = json.loads(message.value.decode("utf-8"))
        record["_kafka_partition"] = message.partition
        record["_kafka_offset"] = message.offset
        record["_ingestion_timestamp"] = ingestion_ts
        records.append(json.dumps(record, ensure_ascii=False))

    consumer.close()
    print(f"Nombre total d'avis lus depuis Kafka : {len(records)}")

    if not records:
        print("Aucun message trouvé dans le topic. Vérifiez que producer.py a bien été lancé.")
        return

    client = Minio(
        MINIO_ENDPOINT,
        access_key=MINIO_ACCESS_KEY,
        secret_key=MINIO_SECRET_KEY,
        secure=False,
    )

    if not client.bucket_exists(BUCKET_NAME):
        client.make_bucket(BUCKET_NAME)
        print(f"Bucket '{BUCKET_NAME}' créé.")

    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    object_key = f"bronze/avis_apps/ingestion_date={date_str}/avis_apps_raw.jsonl"
    payload = "\n".join(records).encode("utf-8")

    client.put_object(
        bucket_name=BUCKET_NAME,
        object_name=object_key,
        data=io.BytesIO(payload),
        length=len(payload),
        content_type="application/x-ndjson",
    )

    print(f"Succès : {len(records)} avis enregistrés dans s3://{BUCKET_NAME}/{object_key}")


if __name__ == "__main__":
    main()