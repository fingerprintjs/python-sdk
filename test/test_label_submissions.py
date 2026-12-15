from datetime import datetime, timezone
from urllib.parse import urlencode

from fingerprint_server_sdk import (
    BadRequestException,
    ErrorCode,
    ForbiddenException,
    LabelSubmissionSearch,
    LabelSubmissionStatus,
    ServiceException,
    TooManyRequestsException,
)
from test.api_test_base import ApiTestBase


class TestLabelSubmissions(ApiTestBase):
    """Unit tests for GET /label-submissions"""

    def _expect(self, status: int, response_file: str, query: str = '') -> None:
        self.mock_request(
            'GET',
            f'/label-submissions{query}',
            fields=[],
            response_status_code=status,
            response_data_file=response_file,
        )

    def test_list_label_submissions(self) -> None:
        self._expect(200, 'labels/label_submissions_200.json')

        response = self.api.list_label_submissions()

        self.assertIsInstance(response, LabelSubmissionSearch)
        self.assertEqual(2, len(response.submissions))
        first = response.submissions[0]
        self.assertEqual('1786370416667.4gsLK5', first.source_id)
        self.assertEqual(LabelSubmissionStatus.COMPLETED, first.status)
        self.assertEqual(datetime(2026, 8, 31, 9, 12, 44, tzinfo=timezone.utc), first.submitted_at)
        self.assertEqual(2, first.total_applied)
        self.assertEqual(LabelSubmissionStatus.RUNNING, response.submissions[1].status)
        self.assertEqual('MTc4NjM3MDQwOTIxMDoxNzg2MzcwNDA5MjEwLm1RN3ZSdA', response.pagination_key)

    def test_list_label_submissions_query_params(self) -> None:
        """Statuses use the repeated keys syntax"""
        params = [
            ('status', 'queued'),
            ('status', 'running'),
            ('limit', '5'),
            ('pagination_key', 'abc'),
        ]
        self._expect(200, 'labels/label_submissions_200.json', f'?{urlencode(params)}')

        self.api.list_label_submissions(
            status=[LabelSubmissionStatus.QUEUED, LabelSubmissionStatus.RUNNING],
            limit=5,
            pagination_key='abc',
        )

    def test_list_label_submissions_bad_request(self) -> None:
        self._expect(400, 'errors/400_label_submission_status_invalid.json')

        with self.assertRaises(BadRequestException) as context:
            self.api.list_label_submissions()

        self.assertEqual(ErrorCode.REQUEST_CANNOT_BE_PARSED, context.exception.data.error.code)
        self.assertEqual('invalid status', context.exception.data.error.message)

    def test_list_label_submissions_forbidden(self) -> None:
        self._expect(403, 'errors/403_feature_not_enabled.json')

        with self.assertRaises(ForbiddenException) as context:
            self.api.list_label_submissions()

        self.assertEqual(ErrorCode.FEATURE_NOT_ENABLED, context.exception.data.error.code)

    def test_list_label_submissions_internal_server_error(self) -> None:
        self._expect(500, 'errors/500_internal_server_error.json')

        with self.assertRaises(ServiceException) as context:
            self.api.list_label_submissions()

        self.assertEqual(500, context.exception.status)

    def test_list_label_submissions_too_many_requests(self) -> None:
        self._expect(429, 'errors/429_too_many_requests.json')

        with self.assertRaises(TooManyRequestsException) as context:
            self.api.list_label_submissions()

        self.assertEqual(429, context.exception.status)
        self.assertEqual(ErrorCode.TOO_MANY_REQUESTS, context.exception.data.error.code)
