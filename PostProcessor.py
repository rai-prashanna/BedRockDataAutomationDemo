import json
import boto3

sts_client = boto3.client('sts')
account_id = sts_client.get_caller_identity()['Account']
current_region = 'us-east-1'

s3 = boto3.client('s3')
bucket = "invoice-automation-incoming-prai2026"
key = "bda/output/a377753a-c4d5-47d6-8427-ca011ad420b6/0/custom_output/0/result.json"

# obj = s3.get_object(Bucket=bucket, Key=key)
# json_obj = json.loads(obj['Body'].read())

with open("result.json", "r", encoding="utf-8") as f:
    json_obj = json.load(f)

invoice = json_obj["inference_result"]

extracted = {
    "invoice_number": invoice.get("invoice_number", None),
    "company": invoice.get("company_name", None),
    "total": invoice.get("total", None),
    "due_date": invoice.get("due_date", None),
    "account_number": invoice.get("payment_details", {}).get("account_number", None)
}

print(extracted)