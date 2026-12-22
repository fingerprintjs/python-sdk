from fingerprint_server_sdk import (
    ErrorCode,
    LabelSubmissionError,
    LabelSubmissionRejectedError,
)
from test.api_test_base import ApiTestBase

SOURCE_ID = '1786370416667.4gsLK5'
EVENT_ID = '1735401600000.AbCdEf'


class TestLabelSubmissionRejectedError(ApiTestBase):
    """Deserialization of the 422 body returned by POST /labels and POST /labels/bulk"""

    def test_from_json_single_event(self) -> None:
        data = self.read_mock('labels/labels_422_rejected.json')

        rejected = LabelSubmissionRejectedError.from_dict(data)

        self.assertIsInstance(rejected, LabelSubmissionRejectedError)
        self.assertIs(ErrorCode.LABEL_SUBMISSION_REJECTED, rejected.error.code)
        self.assertEqual('label_submission_rejected', rejected.error.code)
        self.assertEqual("the event can't be labeled, nothing was stored", rejected.error.message)
        self.assertEqual(SOURCE_ID, rejected.source_id)
        self.assertEqual([EVENT_ID], list(rejected.label_submission_errors))
        error = rejected.label_submission_errors[EVENT_ID][0]
        self.assertIsInstance(error, LabelSubmissionError)
        self.assertEqual('event_too_old', error.code)
        self.assertEqual('event is older than 30 days', error.message)

    def test_from_json_bulk(self) -> None:
        data = self.read_mock('labels/bulk_422_rejected.json')

        rejected = LabelSubmissionRejectedError.from_dict(data)

        self.assertIsInstance(rejected, LabelSubmissionRejectedError)
        self.assertEqual('label_submission_rejected', rejected.error.code)
        self.assertEqual(SOURCE_ID, rejected.source_id)
        errors = rejected.label_submission_errors
        self.assertEqual([EVENT_ID, '1786370410000.Zq8RtY'], list(errors))
        self.assertEqual('event_too_old', errors[EVENT_ID][0].code)
        self.assertEqual('event is older than 180 days', errors[EVENT_ID][0].message)
        self.assertEqual('duplicate_event_id', errors['1786370410000.Zq8RtY'][0].code)

    def test_round_trip(self) -> None:
        data = self.read_mock('labels/bulk_422_rejected.json')

        rejected = LabelSubmissionRejectedError.from_dict(data)

        self.assertEqual(data, rejected.to_dict())
