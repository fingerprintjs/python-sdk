from fingerprint_server_sdk import (
    ApiException,
    BadRequestException,
    ErrorCode,
    ErrorResponse,
    LabelSubmissionEventOutcome,
    LabelSubmissionEventRequest,
    LabelSubmissionEventResult,
    ServiceException,
    UnprocessableEntityException,
)
from test.api_test_base import ApiTestBase


class TestLabels(ApiTestBase):
    """Unit tests for POST /labels"""

    def setUp(self) -> None:
        super().setUp()
        self.request_json = self.read_mock('labels/labels.json')
        self.request = LabelSubmissionEventRequest.from_dict(self.request_json)

    def _expect(self, status: int, response_file: str) -> None:
        self.mock_request(
            'POST',
            '/labels',
            body=None,
            expected_json_body=self.request_json,
            response_status_code=status,
            response_data_file=response_file,
        )

    def test_submit_event_fraud_labels(self) -> None:
        self._expect(200, 'labels/labels_200.json')

        result = self.api.submit_event_fraud_labels(self.request)

        self.assertIsInstance(result, LabelSubmissionEventResult)
        self.assertEqual('1786370416667.4gsLK5', result.source_id)
        self.assertEqual('1735401600000.AbCdEf', result.event_id)
        self.assertEqual(LabelSubmissionEventOutcome.APPLIED, result.status)

    def test_submit_event_fraud_labels_rejected(self) -> None:
        """422 carries a LabelSubmissionEventResult, not an ErrorResponse"""
        self._expect(422, 'labels/labels_422_rejected.json')

        with self.assertRaises(UnprocessableEntityException) as context:
            self.api.submit_event_fraud_labels(self.request)

        result = context.exception.data
        self.assertIsInstance(result, LabelSubmissionEventResult)
        self.assertEqual(LabelSubmissionEventOutcome.REJECTED, result.status)
        self.assertEqual('event_too_old', result.errors[0].code)

    def test_submit_event_fraud_labels_bad_request(self) -> None:
        self._expect(400, 'errors/400_request_body_invalid.json')

        with self.assertRaises(BadRequestException) as context:
            self.api.submit_event_fraud_labels(self.request)

        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(ErrorCode.REQUEST_CANNOT_BE_PARSED, context.exception.data.error.code)

    def test_submit_event_fraud_labels_payload_too_large(self) -> None:
        self._expect(413, 'errors/413_payload_too_large.json')

        with self.assertRaises(ApiException) as context:
            self.api.submit_event_fraud_labels(self.request)

        self.assertEqual(413, context.exception.status)
        self.assertEqual(ErrorCode.PAYLOAD_TOO_LARGE, context.exception.data.error.code)

    def test_submit_event_fraud_labels_service_unavailable(self) -> None:
        self._expect(503, 'errors/503_service_unavailable.json')

        with self.assertRaises(ServiceException) as context:
            self.api.submit_event_fraud_labels(self.request)

        self.assertEqual(ErrorCode.SERVICE_UNAVAILABLE, context.exception.data.error.code)
