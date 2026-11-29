import json
import os
import time
import boto3

ENDPOINT = "http://localstack:4566"
dynamodb = boto3.resource("dynamodb", endpoint_url=ENDPOINT, region_name="us-east-1")
sns = boto3.client("sns", endpoint_url=ENDPOINT, region_name="us-east-1")

TABLE_QUENTE = dynamodb.Table("clinsense_quente")
TABLE_ALERTAS = dynamodb.Table("clinsense_alertas")
SNS_TOPIC_ARN = os.environ["SNS_TOPIC_ARN"]


def handler(event, context):
    now = int(time.time())
    bpm = int(event["bpm"])
    spo2 = int(event["spo2"])
    patient_id = event["patient_id"]
    ts = event["ts"]

    TABLE_QUENTE.put_item(Item={
        "patient_id": patient_id,
        "ts": ts,
        "bpm": bpm,
        "spo2": spo2,
        "ttl": now + 86400,
    })

    bpm_max = int(os.environ.get("BPM_MAX_THRESHOLD", "120"))
    bpm_min = int(os.environ.get("BPM_MIN_THRESHOLD", "50"))
    spo2_min = int(os.environ.get("SPO2_MIN_THRESHOLD", "92"))

    if bpm > bpm_max or bpm < bpm_min or spo2 < spo2_min:
        alerta = {
            "patient_id": patient_id,
            "ts": ts,
            "bpm": bpm,
            "spo2": spo2,
            "motivo": f"Threshold violado (BPM={bpm}, SpO2={spo2})",
            "ttl": now + (30 * 86400),
        }
        TABLE_ALERTAS.put_item(Item=alerta)
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject=f"ALERTA ClinSense Maua - Paciente {patient_id}",
            Message=json.dumps(alerta),
        )
        print(f"ALERTA DISPARADO: {json.dumps(alerta)}")

    return {"statusCode": 200, "body": "ok"}
