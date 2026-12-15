import os
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv

from fingerprint_server_sdk import (
    Configuration,
    FingerprintApi,
    LabelSubmissionBulkEvent,
    LabelSubmissionBulkOutcome,
    LabelSubmissionBulkRequest,
    LabelSubmissionEventOutcome,
    LabelSubmissionEventRequest,
    LabelSubmissionLabel,
    LabelSubmissionStatus,
    LabelSubmissionUploadRequest,
    NotFoundException,
)
from fingerprint_server_sdk.configuration import Region
from fingerprint_server_sdk.rest import ApiException


@dataclass(frozen=True)
class AppConfig:
    api_key: str
    region: Region


def load_config() -> AppConfig:
    load_dotenv()
    api_key = os.getenv('PRIVATE_KEY')
    if not api_key:
        print('Error: PRIVATE_KEY environment variable not set', file=sys.stderr)
        sys.exit(1)
    region_str = (os.getenv('REGION') or 'us').upper()
    region = Region[region_str]
    return AppConfig(api_key=api_key, region=region)


def make_client(cfg: AppConfig) -> FingerprintApi:
    configuration = Configuration(api_key=cfg.api_key, region=cfg.region)
    return FingerprintApi(configuration)


def create_range(days: int) -> tuple[datetime, int]:
    end = datetime.now(tz=timezone.utc)
    start = end - timedelta(days=days)
    return start, int(end.timestamp() * 1000)


def main() -> int:
    cfg = load_config()
    api = make_client(cfg)

    start, end = create_range(29)

    # FingerprintApi->search_events usage example
    try:
        search_events_response = api.search_events(2, start=start, end=end)
        if len(search_events_response.events) == 0:
            print('FingerprintApi.search_events: is empty', file=sys.stderr)
            return 1
        first_event = search_events_response.events[0]
        event_id = first_event.event_id
        print('\n\n\nSearch events response: \n', search_events_response)
        search_events_response_second_page = api.search_events(
            2, start=start, end=end, pagination_key=search_events_response.pagination_key
        )

        if len(search_events_response_second_page.events) == 0:
            print('Second page of FingerprintApi.search_events: is empty', file=sys.stderr)
            return 1

    except ApiException as e:
        print(f'Exception when calling FingerprintApi.search_events: {e}\n', file=sys.stderr)
        return 1

    # Use existing event_id from FingerprintApi->search_events response to check get_event method
    try:
        event_response = api.get_event(event_id)
        print('\n\n\nEvent response: \n', event_response)

    except ApiException as e:
        print(f'Exception when calling FingerprintApi.get_event: {e}\n', file=sys.stderr)
        return 1

    # Check that old events are still match expected format
    try:
        search_events_response_old = api.search_events(1, start=start, end=end, reverse=True)
        if len(search_events_response_old.events) == 0:
            print('FingerprintApi.search_events: is empty for old events\n', file=sys.stderr)
            return 1
        old_event = search_events_response_old.events[0]
        event_id_old = old_event.event_id

        if event_id_old == event_id:
            print('Old events are identical to new\n', file=sys.stderr)
            return 1

        api.get_event(event_id_old)
        print('\n\n\nOld events are good\n')
    except ApiException as e:
        print(f'Exception when trying to read old data: {e}\n', file=sys.stderr)
        return 1

    if check_labels(api, event_id) != 0:
        return 1

    print('Checks passed!')
    return 0


def check_labels(api: FingerprintApi, event_id: str) -> int:
    # `non_fraud: true` keeps reruns safe on the shared test workspace
    labels = [LabelSubmissionLabel(label='non_fraud', state=True)]

    try:
        event_result = api.submit_event_fraud_labels(
            LabelSubmissionEventRequest(event_id=event_id, labels=labels)
        )
        if event_result.status not in (
            LabelSubmissionEventOutcome.APPLIED,
            LabelSubmissionEventOutcome.UNCHANGED,
        ):
            print(f'Unexpected submit_event_fraud_labels result: {event_result}', file=sys.stderr)
            return 1
        print('\n\n\nSubmit event fraud labels response: \n', event_result)

        bulk_result = api.submit_bulk_fraud_labels(
            LabelSubmissionBulkRequest(
                events=[LabelSubmissionBulkEvent(event_id=event_id, labels=labels)]
            )
        )
        if bulk_result.status != LabelSubmissionBulkOutcome.QUEUED:
            print(f'Unexpected submit_bulk_fraud_labels result: {bulk_result}', file=sys.stderr)
            return 1

        submission = api.get_label_submission(bulk_result.source_id)
        if submission.source_id != bulk_result.source_id:
            print(f'get_label_submission returned {submission.source_id}', file=sys.stderr)
            return 1
        print('\n\n\nLabel submission response: \n', submission)

        # Requests a destination only, nothing is uploaded
        destination = api.start_fraud_labels_upload(
            LabelSubmissionUploadRequest(file_name='functional-test.csv')
        )
        if not destination.source_id or not destination.upload_url:
            print(f'Unexpected start_fraud_labels_upload result: {destination}', file=sys.stderr)
            return 1

        listed = api.list_label_submissions(limit=2)
        if not listed.submissions:
            print('FingerprintApi.list_label_submissions: is empty', file=sys.stderr)
            return 1

        completed = api.list_label_submissions(status=[LabelSubmissionStatus.COMPLETED], limit=5)
        if any(s.status != LabelSubmissionStatus.COMPLETED for s in completed.submissions):
            print('list_label_submissions ignored the status filter', file=sys.stderr)
            return 1
    except ApiException as e:
        print(f'Exception when checking Fraud Labels: {e}\n', file=sys.stderr)
        return 1

    try:
        api.get_label_submission('1662542583652.pLBzes')
        print('get_label_submission did not raise for an unknown source_id', file=sys.stderr)
        return 1
    except NotFoundException:
        pass
    except ApiException as e:
        print(f'Exception when calling get_label_submission: {e}\n', file=sys.stderr)
        return 1

    print('\n\n\nFraud Labels checks passed\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
