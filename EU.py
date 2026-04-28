import os
import boto3
from utils.helper_functions import get_bucket_and_key, wait_for_job_to_complete
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = os.getenv('PROJECT_ID')
default_bucket = os.getenv('DEFAULT_BUCKET')
output_bucket = os.getenv('OUTPUT_BUCKET')

current_region = os.getenv('CURRENT_REGION')
local_download_path = os.getenv('SOURCE_FILE_PATH')
bda_s3_output_location = f's3://{output_bucket}'


sts_client = boto3.client('sts')
account_id = sts_client.get_caller_identity()['Account']
s3_client = boto3.client('s3')

# Initialize Bedrock Data Automation client
bda_client = boto3.client('bedrock-data-automation', region_name=current_region)
bda_runtime_client = boto3.client('bedrock-data-automation-runtime', region_name=current_region)

# Get S3 event details
bda_s3_input_location = f's3://{default_bucket}/bda/input'
print(f"My BDA output s3 URI: {bda_s3_output_location}")
local_file_name = "invoice_0010.pdf"
file_path_local = f"{local_download_path}/{local_file_name}"
os.makedirs(local_download_path, exist_ok=True)

# Upload the document to S3
document_s3_uri = f'{bda_s3_input_location}/{local_file_name}'

target_s3_bucket, target_s3_key = get_bucket_and_key(document_s3_uri)
s3_client.upload_file(file_path_local, target_s3_bucket, target_s3_key)

print(f"Downloaded file to: {file_path_local}")
print(f"Uploaded file to S3: {target_s3_key}")
print(f"document_s3_uri: {document_s3_uri}")


data_automation_arn = f"arn:aws:bedrock:{current_region}:{account_id}:data-automation-project/{PROJECT_ID}"

response = bda_runtime_client.invoke_data_automation_async(
    inputConfiguration={
        's3Uri': document_s3_uri
    },
    outputConfiguration={
        's3Uri': f'{bda_s3_output_location}'
    },
    dataAutomationProfileArn=f'arn:aws:bedrock:{current_region}:{account_id}:data-automation-profile/eu.data-automation-v1',
    dataAutomationConfiguration={
        'dataAutomationProjectArn': data_automation_arn, 'stage': 'LIVE'
    }
)

invocation_arn = response['invocationArn']
job_id = invocation_arn.split('/')[-1]

print(f"✓ Bedrock invocation started: {invocation_arn}")
print(f"Job ID: {job_id}")
print(f"End ")
