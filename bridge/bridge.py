import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv
import paho.mqtt.client as mqtt

load_dotenv()

LS_ENDPOINT = os.getenv("LOCALSTACK_ENDPOINT", "http://127.0.0.1:4566")
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "http://127.0.0.1:9000")

firehose = boto3.client("firehose", endpoint_url=LS_ENDPOINT, region_name="us-east-1")
lambda_client = boto3.client("lambda", endpoint_url=LS_ENDPOINT, region_name="us-east-1")
minio_s3 = boto3.client(
    "s3",
    endpoint_url=MINIO_ENDPOINT,
    aws_access_key_id=os.getenv("MINIO_ROOT_USER"),
    aws_secret_access_key=os.getenv("MINIO_ROOT_PASSWORD"),
    region_name="us-east-1",
)

try:
    minio_s3.head_bucket(Bucket="clinsense-raw")
except ClientError:
    minio_s3.create_bucket(Bucket="clinsense-raw")

executor = ThreadPoolExecutor(max_workers=8)


def send_cold(payload_bytes: bytes, data: dict):
    firehose.put_record(
        DeliveryStreamName="clinsense-firehose",
        Record={"Data": payload_bytes + b"\n"},
    )
    dt = datetime.fromisoformat(data["ts"].replace("Z", "+00:00"))
    key = (
        f"year={dt.year}/month={dt.month:02d}/day={dt.day:02d}/hour={dt.hour:02d}/"
        f"{data['patient_id']}_{dt.strftime('%Y%m%dT%H%M%SZ')}.json"
    )
    minio_s3.put_object(Bucket="clinsense-raw", Key=key, Body=payload_bytes)


def send_hot(payload_bytes: bytes):
    lambda_client.invoke(
        FunctionName="clinsense_detector",
        InvocationType="Event",
        Payload=payload_bytes,
    )


def on_message(client, userdata, msg):
    data = json.loads(msg.payload.decode("utf-8"))
    executor.submit(send_cold, msg.payload, data)
    executor.submit(send_hot, msg.payload)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set(os.getenv("MQTT_USER"), os.getenv("MQTT_PASSWORD"))
client.on_message = on_message
client.connect("127.0.0.1", 1883, 60)
client.subscribe("clinsense/pacientes/+/telemetria", qos=1)
print("Bridge paralela rodando (Mosquitto -> Firehose/MinIO + Lambda)...")
client.loop_forever()
