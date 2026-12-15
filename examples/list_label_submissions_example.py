import os

from dotenv import load_dotenv

import fingerprint_server_sdk
from fingerprint_server_sdk import ApiException, LabelSubmissionStatus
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
    statuses = [LabelSubmissionStatus.QUEUED, LabelSubmissionStatus.RUNNING]
    response = api_instance.list_label_submissions(status=statuses, limit=5)
    for submission in response.submissions:
        print(f'{submission.source_id} ({submission.source_type}): {submission.status.value}')

    if response.pagination_key:
        next_page = api_instance.list_label_submissions(
            status=statuses, limit=5, pagination_key=response.pagination_key
        )
        print(f'Found {len(next_page.submissions)} more submissions on next page')
except ApiException as e:
    print(f'Exception when calling list_label_submissions: {e}')
    exit(1)

exit(0)
