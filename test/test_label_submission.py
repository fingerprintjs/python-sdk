import json

from fingerprint_server_sdk import (
    ErrorCode,
    ForbiddenException,
    LabelSubmission,
    LabelSubmissionStatus,
    NotFoundException,
    ServiceException,
    TooManyRequestsException,
)
from test.api_test_base import ApiTestBase

SOURCE_ID = '1786370416667.4gsLK5'


class TestLabelSubmission(ApiTestBase):
    """Unit tests for GET /label-submissions/{source_id}"""

    def _expect(self, status: int, response_file: str) -> None:
        self.mock_request(
            'GET',
            f'/label-submissions/{SOURCE_ID}',
            fields=[],
            response_status_code=status,
            response_data_file=response_file,
        )

    def test_get_label_submission(self) -> None:
        self._expect(200, 'labels/label_submission_200.json')

        submission = self.api.get_label_submission(SOURCE_ID)

        self.assertIsInstance(submission, LabelSubmission)
        self.assertEqual(SOURCE_ID, submission.source_id)
        self.assertEqual('api_csv', submission.source_type)
        self.assertEqual('fraud-labels-2026-08-31.csv', submission.source_context)
        self.assertEqual(LabelSubmissionStatus.COMPLETED, submission.status)
        self.assertEqual(2, submission.total_unprocessable)
        self.assertEqual('1786370416000.Zx9Qw2', next(iter(submission.errors)))

    def test_get_label_submission_expired(self) -> None:
        data = self.read_mock('labels/label_submission_200.json')
        data['status'] = 'expired'
        self.mock_request(
            'GET',
            f'/label-submissions/{SOURCE_ID}',
            fields=[],
            response_text=json.dumps(data),
        )

        submission = self.api.get_label_submission(SOURCE_ID)

        self.assertIs(LabelSubmissionStatus.EXPIRED, submission.status)
        self.assertEqual('expired', submission.status)

    def test_get_label_submission_not_found(self) -> None:
        self._expect(404, 'errors/404_label_submission_not_found.json')

        with self.assertRaises(NotFoundException) as context:
            self.api.get_label_submission(SOURCE_ID)

        self.assertEqual(ErrorCode.LABEL_SUBMISSION_NOT_FOUND, context.exception.data.error.code)

    def test_get_label_submission_forbidden(self) -> None:
        self._expect(403, 'errors/403_feature_not_enabled.json')

        with self.assertRaises(ForbiddenException) as context:
            self.api.get_label_submission(SOURCE_ID)

        self.assertEqual(ErrorCode.FEATURE_NOT_ENABLED, context.exception.data.error.code)

    def test_get_label_submission_too_many_requests(self) -> None:
        self._expect(429, 'errors/429_too_many_requests.json')

        with self.assertRaises(TooManyRequestsException) as context:
            self.api.get_label_submission(SOURCE_ID)

        self.assertEqual(429, context.exception.status)
        self.assertEqual(ErrorCode.TOO_MANY_REQUESTS, context.exception.data.error.code)

    def test_get_label_submission_internal_server_error(self) -> None:
        self._expect(500, 'errors/500_internal_server_error.json')

        with self.assertRaises(ServiceException) as context:
            self.api.get_label_submission(SOURCE_ID)

        self.assertEqual(500, context.exception.status)
        self.assertEqual(ErrorCode.FAILED, context.exception.data.error.code)
