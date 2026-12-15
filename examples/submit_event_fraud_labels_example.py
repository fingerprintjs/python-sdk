import os

from dotenv import load_dotenv

import fingerprint_server_sdk
from fingerprint_server_sdk import (
    ApiException,
    LabelSubmissionEventRequest,
    LabelSubmissionLabel,
    UnprocessableEntityException,
)
from fingerprint_server_sdk.configuration import Region

load_dotenv()

# configure
region_str = os.environ.get('REGION', 'us').upper()
configuration = fingerprint_server_sdk.Configuration(
    api_key=os.environ['PRIVATE_KEY'], region=Region[region_str]
)

# create an instance of the API class
api_instance = fingerprint_server_sdk.FingerprintApi(configuration)

# The event must be no more than 30 days old
request = LabelSubmissionEventRequest(
    event_id=os.environ['LABEL_EVENT_ID'],
    labels=[LabelSubmissionLabel(label=os.environ['FRAUD_LABEL'], state=True)],
)

try:
    result = api_instance.submit_event_fraud_labels(request)
    # `applied` or `unchanged`
    print(f'Submission {result.source_id}: {result.status.value}')
except UnprocessableEntityException as e:
    # 422 carries a LabelSubmissionEventResult, not an ErrorResponse
    for error in (e.data.errors if e.data else None) or []:
        print(f'Rejected: {error.code} - {error.message}')
    exit(1)
except ApiException as e:
    print(f'Exception when calling submit_event_fraud_labels: {e}')
    exit(1)

exit(0)
