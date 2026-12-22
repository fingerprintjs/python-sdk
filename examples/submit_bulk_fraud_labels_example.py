import os

from dotenv import load_dotenv

import fingerprint_server_sdk
from fingerprint_server_sdk import (
    ApiException,
    LabelSubmissionBulkEvent,
    LabelSubmissionBulkRequest,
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

# Up to 1,000 events, each no more than six months old
request = LabelSubmissionBulkRequest(
    events=[
        LabelSubmissionBulkEvent(
            event_id=os.environ['LABEL_EVENT_ID'],
            labels=[LabelSubmissionLabel(label=os.environ['FRAUD_LABEL'], state=True)],
        )
    ]
)

try:
    result = api_instance.submit_bulk_fraud_labels(request)
    # Processed asynchronously, track it with get_label_submission
    print(f'Queued submission: {result.source_id}')
except UnprocessableEntityException as e:
    # 422: nothing was queued, the reasons are keyed by event ID
    errors = e.data.label_submission_errors if e.data else {}
    for event_id, event_errors in errors.items():
        for error in event_errors:
            print(f'Rejected {event_id}: {error.code} - {error.message}')
    exit(1)
except ApiException as e:
    print(f'Exception when calling submit_bulk_fraud_labels: {e}')
    exit(1)

exit(0)
