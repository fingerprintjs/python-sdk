from fingerprint_server_sdk import (
    ApiException,
    BadRequestException,
    ErrorCode,
    ErrorResponse,
    ForbiddenException,
    LabelSubmissionBulkOutcome,
    LabelSubmissionBulkRequest,
    LabelSubmissionBulkResult,
    LabelSubmissionRejectedError,
    ServiceException,
    TooManyRequestsException,
    UnprocessableEntityException,
)
from test.api_test_base import ApiTestBase


class TestLabelsBulk(ApiTestBase):
    """Unit tests for POST /labels/bulk"""

    def setUp(self) -> None:
        super().setUp()
        self.request_json = self.read_mock('labels/bulk.json')
        self.request = LabelSubmissionBulkRequest.from_dict(self.request_json)

    def _expect(self, status: int, response_file: str) -> None:
        self.mock_request(
            'POST',
            '/labels/bulk',
            body=None,
            expected_json_body=self.request_json,
            response_status_code=status,
            response_data_file=response_file,
        )

    def test_submit_bulk_fraud_labels(self) -> None:
        self._expect(202, 'labels/bulk_202.json')

        result = self.api.submit_bulk_fraud_labels(self.request)

        self.assertIsInstance(result, LabelSubmissionBulkResult)
        self.assertEqual('1786370416667.4gsLK5', result.source_id)
        self.assertEqual(LabelSubmissionBulkOutcome.QUEUED, result.status)
        self.assertFalse(result.errors)

    def test_submit_bulk_fraud_labels_rejected(self) -> None:
        """422 carries a LabelSubmissionRejectedError with errors keyed by event ID"""
        self._expect(422, 'labels/bulk_422_rejected.json')

        with self.assertRaises(UnprocessableEntityException) as context:
            self.api.submit_bulk_fraud_labels(self.request)

        self.assertEqual(422, context.exception.status)
        rejected = context.exception.data
        self.assertIsInstance(rejected, LabelSubmissionRejectedError)
        self.assertIs(ErrorCode.LABEL_SUBMISSION_REJECTED, rejected.error.code)
        self.assertEqual('label_submission_rejected', rejected.error.code)
        self.assertEqual(
            "the batch contains events that can't be labeled, nothing was queued",
            rejected.error.message,
        )
        self.assertEqual('1786370416667.4gsLK5', rejected.source_id)
        errors = rejected.label_submission_errors
        self.assertEqual(['1735401600000.AbCdEf', '1786370410000.Zq8RtY'], list(errors))
        self.assertEqual('event_too_old', errors['1735401600000.AbCdEf'][0].code)
        self.assertEqual('duplicate_event_id', errors['1786370410000.Zq8RtY'][0].code)

    def test_submit_bulk_fraud_labels_bad_request(self) -> None:
        self._expect(400, 'errors/400_request_body_invalid.json')

        with self.assertRaises(BadRequestException) as context:
            self.api.submit_bulk_fraud_labels(self.request)

        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(ErrorCode.REQUEST_CANNOT_BE_PARSED, context.exception.data.error.code)

    def test_submit_bulk_fraud_labels_payload_too_large(self) -> None:
        self._expect(413, 'errors/413_payload_too_large.json')

        with self.assertRaises(ApiException) as context:
            self.api.submit_bulk_fraud_labels(self.request)

        self.assertEqual(413, context.exception.status)
        self.assertEqual(ErrorCode.PAYLOAD_TOO_LARGE, context.exception.data.error.code)

    def test_submit_bulk_fraud_labels_too_many_requests(self) -> None:
        self._expect(429, 'errors/429_too_many_requests.json')

        with self.assertRaises(TooManyRequestsException) as context:
            self.api.submit_bulk_fraud_labels(self.request)

        self.assertEqual(ErrorCode.TOO_MANY_REQUESTS, context.exception.data.error.code)

    def test_submit_bulk_fraud_labels_forbidden(self) -> None:
        self._expect(403, 'errors/403_feature_not_enabled.json')

        with self.assertRaises(ForbiddenException) as context:
            self.api.submit_bulk_fraud_labels(self.request)

        self.assertEqual(403, context.exception.status)
        self.assertEqual(ErrorCode.FEATURE_NOT_ENABLED, context.exception.data.error.code)

    def test_submit_bulk_fraud_labels_internal_server_error(self) -> None:
        self._expect(500, 'errors/500_internal_server_error.json')

        with self.assertRaises(ServiceException) as context:
            self.api.submit_bulk_fraud_labels(self.request)

        self.assertEqual(500, context.exception.status)
        self.assertEqual(ErrorCode.FAILED, context.exception.data.error.code)
