from fingerprint_server_sdk import (
    BadRequestException,
    Configuration,
    ErrorCode,
    ErrorResponse,
    ForbiddenException,
    NotFoundException,
    TooManyRequestsException,
)
from fingerprint_server_sdk.configuration import Region
from test.api_test_base import ApiTestBase
from test.mock_pool_manager import MockPoolManager


class TestVisitor(ApiTestBase):
    """Unit tests for /visitors/{visitor_id}"""

    @staticmethod
    def delete_visitor_path(visitor_id, region: Region = Region.US):
        base = Configuration.get_host(region)
        return f'{base}/visitors/{visitor_id}'

    def test_delete_visitor_data(self) -> None:
        """Test case for delete_visitor_data

        Delete data by visitor ID
        """
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        visitor_id = 'XXXXXXXXXXXXXXXXXXXX'
        mock_pool.expect_request(
            'DELETE',
            self.delete_visitor_path(visitor_id),
            body=None,
            response_text='{}',
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
        )

        self.api.delete_visitor_data(visitor_id)

    def test_delete_visitor_data_bad_request(self) -> None:
        """Test case for delete_visitor_data with 400 Bad Request response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        visitor_id = 'invalid_visitor_id'
        mock_pool.expect_request(
            'DELETE',
            self.delete_visitor_path(visitor_id),
            body=None,
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_status_code=400,
            response_data_file='errors/400_visitor_id_invalid.json',
        )

        with self.assertRaises(BadRequestException) as context:
            self.api.delete_visitor_data(visitor_id)

        self.assertEqual(context.exception.status, 400)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.REQUEST_CANNOT_BE_PARSED)

    def test_delete_visitor_data_forbidden(self) -> None:
        """Test case for delete_visitor_data with 403 Forbidden response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        visitor_id = 'XXXXXXXXXXXXXXXXXXXX'
        mock_pool.expect_request(
            'DELETE',
            self.delete_visitor_path(visitor_id),
            body=None,
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_status_code=403,
            response_data_file='errors/403_feature_not_enabled.json',
        )

        with self.assertRaises(ForbiddenException) as context:
            self.api.delete_visitor_data(visitor_id)

        self.assertEqual(context.exception.status, 403)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.FEATURE_NOT_ENABLED)

    def test_delete_visitor_data_not_found(self) -> None:
        """Test case for delete_visitor_data with 404 Not Found response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        visitor_id = 'nonexistent_visitor_id'
        mock_pool.expect_request(
            'DELETE',
            self.delete_visitor_path(visitor_id),
            body=None,
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_status_code=404,
            response_data_file='errors/404_visitor_not_found.json',
        )

        with self.assertRaises(NotFoundException) as context:
            self.api.delete_visitor_data(visitor_id)

        self.assertEqual(context.exception.status, 404)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.VISITOR_NOT_FOUND)

    def test_delete_visitor_data_too_many_requests(self) -> None:
        """Test case for delete_visitor_data with 429 Too Many Requests response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        visitor_id = 'XXXXXXXXXXXXXXXXXXXX'
        mock_pool.expect_request(
            'DELETE',
            self.delete_visitor_path(visitor_id),
            body=None,
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_status_code=429,
            response_data_file='errors/429_too_many_requests.json',
            response_headers={'Retry-After': '5'},
        )

        with self.assertRaises(TooManyRequestsException) as context:
            self.api.delete_visitor_data(visitor_id)

        self.assertEqual(context.exception.status, 429)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.TOO_MANY_REQUESTS)
