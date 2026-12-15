import os

import urllib3
from dotenv import load_dotenv

import fingerprint_server_sdk
from fingerprint_server_sdk import ApiException, LabelSubmissionUploadRequest
from fingerprint_server_sdk.configuration import Region

load_dotenv()

# configure
region_str = os.environ.get('REGION', 'us').upper()
configuration = fingerprint_server_sdk.Configuration(
    api_key=os.environ['PRIVATE_KEY'], region=Region[region_str]
)

# create an instance of the API class
api_instance = fingerprint_server_sdk.FingerprintApi(configuration)

try:
    destination = api_instance.start_fraud_labels_upload(
        LabelSubmissionUploadRequest(file_name='fraud-labels.csv')
    )
except ApiException as e:
    print(f'Exception when calling start_fraud_labels_upload: {e}')
    exit(1)

# The CSV must have an `event_id` column and a `non_fraud` column
label = os.environ['FRAUD_LABEL']
csv = f'event_id,{label},non_fraud\n{os.environ["LABEL_EVENT_ID"]},true,false\n'

# PUT the file to the returned URL with the returned headers
headers = {name: ', '.join(values) for name, values in destination.upload_headers.items()}
upload = urllib3.request('PUT', destination.upload_url, body=csv.encode(), headers=headers)
if upload.status >= 300:
    print(f'Upload failed with status {upload.status}: {upload.data.decode()}')
    exit(1)

# Processed asynchronously, track it with get_label_submission
print(f'Uploaded fraud labels file, submission: {destination.source_id}')

exit(0)
