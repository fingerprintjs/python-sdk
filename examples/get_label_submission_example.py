import os

from dotenv import load_dotenv

import fingerprint_server_sdk
from fingerprint_server_sdk import ApiException
from fingerprint_server_sdk.configuration import Region

load_dotenv()

# configure
region_str = os.environ.get('REGION', 'us').upper()
configuration = fingerprint_server_sdk.Configuration(
    api_key=os.environ['PRIVATE_KEY'], region=Region[region_str]
)

# create an instance of the API class
api_instance = fingerprint_server_sdk.FingerprintApi(configuration)

# `source_id` returned by submit_bulk_fraud_labels or start_fraud_labels_upload
source_id = os.environ['LABEL_SUBMISSION_ID']

try:
    submission = api_instance.get_label_submission(source_id)
    print(f'Submission {submission.source_id}: {submission.status.value}')
    print(
        f'Applied: {submission.total_applied}, unchanged: {submission.total_unchanged}, '
        f'rejected: {submission.total_rejected}, unprocessable: {submission.total_unprocessable}'
    )
    for event_id, errors in (submission.errors or {}).items():
        for error in errors:
            print(f'{event_id}: {error.code} - {error.message}')
except ApiException as e:
    print(f'Exception when calling get_label_submission: {e}')
    exit(1)

exit(0)
