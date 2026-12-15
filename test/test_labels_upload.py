from fingerprint_server_sdk import (
    ApiException,
    BadRequestException,
    ErrorCode,
    ErrorResponse,
    ForbiddenException,
    LabelSubmissionUploadDestination,
    LabelSubmissionUploadRequest,
    ServiceException,
    TooManyRequestsException,
)
from test.api_test_base import ApiTestBase


class TestLabelsUpload(ApiTestBase):
    """Unit tests for POST /labels/upload"""

    def setUp(self) -> None:
        super().setUp()
        self.request_json = self.read_mock('labels/upload.json')
        self.request = LabelSubmissionUploadRequest.from_dict(self.request_json)

    def _expect(self, status: int, response_file: str) -> None:
        self.mock_request(
            'POST',
            '/labels/upload',
            body=None,
            expected_json_body=self.request_json,
            response_status_code=status,
            response_data_file=response_file,
        )

    def test_start_fraud_labels_upload(self) -> None:
        self._expect(200, 'labels/upload_200.json')

        destination = self.api.start_fraud_labels_upload(self.request)

        self.assertIsInstance(destination, LabelSubmissionUploadDestination)
        self.assertEqual('1788461189161.aUfIb0', destination.source_id)
        self.assertEqual('api_csv', destination.source_type)
        self.assertTrue(destination.upload_url.startswith('https://fraud-labels-ingest.s3'))
        self.assertEqual(['text/csv'], destination.upload_headers['Content-Type'])
        self.assertEqual(['*'], destination.upload_headers['If-None-Match'])

    def test_start_fraud_labels_upload_bad_request(self) -> None:
        self._expect(400, 'errors/400_request_body_invalid.json')

        with self.assertRaises(BadRequestException) as context:
            self.api.start_fraud_labels_upload(self.request)

        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(ErrorCode.REQUEST_CANNOT_BE_PARSED, context.exception.data.error.code)

    def test_start_fraud_labels_upload_payload_too_large(self) -> None:
        self._expect(413, 'errors/413_payload_too_large.json')

        with self.assertRaises(ApiException) as context:
            self.api.start_fraud_labels_upload(self.request)

        self.assertEqual(413, context.exception.status)
        self.assertEqual(ErrorCode.PAYLOAD_TOO_LARGE, context.exception.data.error.code)

    def test_start_fraud_labels_upload_forbidden(self) -> None:
        self._expect(403, 'errors/403_feature_not_enabled.json')

        with self.assertRaises(ForbiddenException) as context:
            self.api.start_fraud_labels_upload(self.request)

        self.assertEqual(ErrorCode.FEATURE_NOT_ENABLED, context.exception.data.error.code)

    def test_start_fraud_labels_upload_too_many_requests(self) -> None:
        self._expect(429, 'errors/429_too_many_requests.json')

        with self.assertRaises(TooManyRequestsException) as context:
            self.api.start_fraud_labels_upload(self.request)

        self.assertEqual(429, context.exception.status)
        self.assertEqual(ErrorCode.TOO_MANY_REQUESTS, context.exception.data.error.code)

    def test_start_fraud_labels_upload_internal_server_error(self) -> None:
        self._expect(500, 'errors/500_internal_server_error.json')

        with self.assertRaises(ServiceException) as context:
            self.api.start_fraud_labels_upload(self.request)

        self.assertEqual(500, context.exception.status)
        self.assertEqual(ErrorCode.FAILED, context.exception.data.error.code)
