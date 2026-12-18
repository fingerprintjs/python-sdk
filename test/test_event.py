import json
from pathlib import Path

from fingerprint_server_sdk import (
    BadRequestException,
    Configuration,
    ConflictException,
    ErrorCode,
    ErrorResponse,
    Event,
    EventRuleActionBlock,
    EventUpdate,
    ForbiddenException,
    GatewayTimeoutException,
    NotFoundException,
    ServiceException,
    TooManyRequestsException,
    VpnOriginCountryConfidence,
)
from fingerprint_server_sdk.configuration import Region
from test.api_test_base import ApiTestBase
from test.mock_pool_manager import MockPoolManager


class TestEvent(ApiTestBase):
    """Unit tests for /events/{event_id}"""

    @staticmethod
    def get_event_path(event_id, region: Region = Region.US):
        base = Configuration.get_host(region)
        return f'{base}/events/{event_id}'

    def test_get_event(self) -> None:
        """Test case for get_event

        Get an event by event ID
        """
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        mock_pool.expect_request(
            'GET',
            self.get_event_path(event_id),
            fields=[],
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_data_file='events/get_event_200.json',
        )

        event_response = self.api.get_event(event_id)
        self.assertIsInstance(event_response, Event)
        self.assertIs(event_response.compromised_device_integrity, False)
        self.assertEqual(event_response.vpn_origin_country, 'DE')
        self.assertIs(
            event_response.vpn_origin_country_confidence, VpnOriginCountryConfidence.HIGH
        )
        self.assertEqual(event_response.vpn_origin_country_confidence, 'high')

    def test_get_event_with_ruleset(self) -> None:
        """Test case for get_event with `ruleset_id`, returning a `rule_action`"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        ruleset_id = 'rs_b1k1blhqpOX3kU'
        mock_pool.expect_request(
            'GET',
            f'{self.get_event_path(event_id)}?ruleset_id={ruleset_id}',
            fields=[],
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_data_file='events/get_event_ruleset_200.json',
        )

        event_response = self.api.get_event(event_id, ruleset_id=ruleset_id)
        rule_action = event_response.rule_action.actual_instance
        self.assertIsInstance(rule_action, EventRuleActionBlock)
        self.assertEqual(rule_action.type, 'block')
        self.assertEqual(rule_action.ruleset_id, ruleset_id)
        self.assertEqual(rule_action.ruleset_updated_at, '2026-01-01T12:30:00.123Z')
        self.assertEqual(rule_action.rule_id, 'r_uE0af8497PFAOD')
        self.assertEqual(rule_action.status_code, 403)

    def test_get_event_with_ruleset_without_ruleset_updated_at(self) -> None:
        """Test case for get_event when `rule_action.ruleset_updated_at` is absent"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        ruleset_id = 'rs_b1k1blhqpOX3kU'
        data = self.read_mock('events/get_event_ruleset_200.json')
        del data['rule_action']['ruleset_updated_at']
        mock_pool.expect_request(
            'GET',
            f'{self.get_event_path(event_id)}?ruleset_id={ruleset_id}',
            fields=[],
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_text=json.dumps(data),
        )

        event_response = self.api.get_event(event_id, ruleset_id=ruleset_id)
        rule_action = event_response.rule_action.actual_instance
        self.assertEqual(rule_action.ruleset_id, ruleset_id)
        self.assertIsNone(rule_action.ruleset_updated_at)

    def _expect_get_event_response_text(self, mock_pool, event_id, response_text) -> None:
        mock_pool.expect_request(
            'GET',
            self.get_event_path(event_id),
            fields=[],
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_text=response_text,
        )

    def test_get_event_compromised_device_integrity_true(self) -> None:
        """Test case for get_event with `compromised_device_integrity` set to true"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        mock_file = Path(__file__).resolve().parent / 'mocks' / 'events' / 'get_event_200.json'
        data = json.loads(mock_file.read_text(encoding='utf-8'))
        data['compromised_device_integrity'] = True
        self._expect_get_event_response_text(mock_pool, event_id, json.dumps(data))

        event_response = self.api.get_event(event_id)
        self.assertIs(event_response.compromised_device_integrity, True)

    def test_get_event_without_compromised_device_integrity(self) -> None:
        """Test case for get_event when `compromised_device_integrity` is absent"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        mock_file = Path(__file__).resolve().parent / 'mocks' / 'events' / 'get_event_200.json'
        data = json.loads(mock_file.read_text(encoding='utf-8'))
        del data['compromised_device_integrity']
        self._expect_get_event_response_text(mock_pool, event_id, json.dumps(data))

        event_response = self.api.get_event(event_id)
        self.assertIsNone(event_response.compromised_device_integrity)

    def test_get_event_with_unknown_field(self) -> None:
        """Test case for get_event with unknown fields in the response

        Validates that the SDK can deserialize an event response that contains
        unknown fields, ignoring them without failing.
        """
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        mock_pool.expect_request(
            'GET',
            self.get_event_path(event_id),
            fields=[],
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_data_file='events/get_event_200_with_unknown_field.json',
        )

        event_response = self.api.get_event(event_id)
        self.assertIsInstance(event_response, Event)
        self.assertEqual(event_response.identification.visitor_id, 'Ibk1527CUFmcnjLwIs4A9')

    def test_get_event_bad_request(self) -> None:
        """Test case for get_event with 400 Bad Request response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = 'invalid'
        mock_pool.expect_request(
            'GET',
            self.get_event_path(event_id),
            fields=[],
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_status_code=400,
            response_data_file='errors/400_event_id_invalid.json',
        )

        with self.assertRaises(BadRequestException) as context:
            self.api.get_event(event_id)

        self.assertEqual(context.exception.status, 400)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.REQUEST_CANNOT_BE_PARSED)

    def test_get_event_forbidden(self) -> None:
        """Test case for get_event with 403 Forbidden response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        mock_pool.expect_request(
            'GET',
            self.get_event_path(event_id),
            fields=[],
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_status_code=403,
            response_data_file='errors/403_secret_api_key_required.json',
        )

        with self.assertRaises(ForbiddenException) as context:
            self.api.get_event(event_id)

        self.assertEqual(context.exception.status, 403)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.SECRET_API_KEY_REQUIRED)

    def test_get_event_not_found(self) -> None:
        """Test case for get_event with 404 Not Found response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = 'nonexistent_event_id'
        mock_pool.expect_request(
            'GET',
            self.get_event_path(event_id),
            fields=[],
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_status_code=404,
            response_data_file='errors/404_event_not_found.json',
        )

        with self.assertRaises(NotFoundException) as context:
            self.api.get_event(event_id)

        self.assertEqual(context.exception.status, 404)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.EVENT_NOT_FOUND)

    def test_get_event_too_many_requests(self) -> None:
        """Test case for get_event with 429 Too Many Requests response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        mock_pool.expect_request(
            'GET',
            self.get_event_path(event_id),
            fields=[],
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_status_code=429,
            response_data_file='errors/429_too_many_requests.json',
        )

        with self.assertRaises(TooManyRequestsException) as context:
            self.api.get_event(event_id)

        self.assertEqual(context.exception.status, 429)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.TOO_MANY_REQUESTS)

    def test_get_event_service_unavailable(self) -> None:
        """Test case for get_event with 503 Service Unavailable response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        mock_pool.expect_request(
            'GET',
            self.get_event_path(event_id),
            fields=[],
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_status_code=503,
            response_data_file='errors/503_service_unavailable.json',
        )

        with self.assertRaises(ServiceException) as context:
            self.api.get_event(event_id)

        self.assertNotIsInstance(context.exception, GatewayTimeoutException)
        self.assertEqual(context.exception.status, 503)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.SERVICE_UNAVAILABLE)

    def test_get_event_gateway_timeout(self) -> None:
        """Test case for get_event with 504 Gateway Timeout response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        mock_pool.expect_request(
            'GET',
            self.get_event_path(event_id),
            fields=[],
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            response_status_code=504,
            response_data_file='errors/504_search_timeout_exceeded.json',
        )

        with self.assertRaises(GatewayTimeoutException) as context:
            self.api.get_event(event_id)

        self.assertEqual(context.exception.status, 504)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.FAILED)

    def test_update_event(self) -> None:
        """Test case for update_event

        Update an event
        """
        test_cases = [
            (EventUpdate(linked_id='qwe'), '{"linkedId": "qwe"}'),
            (EventUpdate(tags={'qwe': 123}), '{"tags": {"qwe": 123}}'),
            (EventUpdate(suspect=False), '{"suspect": false}'),
            (EventUpdate(suspect=True), '{"suspect": true}'),
            (
                EventUpdate(linked_id='qwe', tags={'qwe': 123}, suspect=False),
                '{"linkedId": "qwe", "tags": {"qwe": 123}, "suspect": false}',
            ),
        ]

        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool

        event_id = '0000000000000.XXXXX'

        for update_body, serialized_body in test_cases:
            mock_pool.expect_request(
                'PATCH',
                self.get_event_path(event_id),
                headers=self.request_headers,
                preload_content=True,
                timeout=None,
                body=serialized_body,
                response_text='OK',
            )

            self.api.update_event(event_id, update_body)

    def test_update_event_bad_request(self) -> None:
        """Test case for update_event with 400 Bad Request response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        update_body = EventUpdate(linked_id='test')
        mock_pool.expect_request(
            'PATCH',
            self.get_event_path(event_id),
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            body='{"linkedId": "test"}',
            response_status_code=400,
            response_data_file='errors/400_request_body_invalid.json',
        )

        with self.assertRaises(BadRequestException) as context:
            self.api.update_event(event_id, update_body)

        self.assertEqual(context.exception.status, 400)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.REQUEST_CANNOT_BE_PARSED)

    def _assert_update_event_bad_request(self, expected_message) -> None:
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        mock_pool.expect_request(
            'PATCH',
            self.get_event_path(event_id),
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            body='{"linkedId": "test"}',
            response_status_code=400,
            response_text=json.dumps({'error': {'code': 'failed', 'message': expected_message}}),
        )

        with self.assertRaises(BadRequestException) as context:
            self.api.update_event(event_id, EventUpdate(linked_id='test'))

        self.assertEqual(context.exception.status, 400)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.FAILED)
        self.assertEqual(context.exception.data.error.message, expected_message)

    def test_update_event_too_old(self) -> None:
        """Test case for update_event on an event older than 10 days"""
        self._assert_update_event_bad_request('event is too old to be updated (> 10 days)')

    def test_update_event_edge_not_updatable(self) -> None:
        """Test case for update_event on an Automation Intelligence (edge) event"""
        self._assert_update_event_bad_request('edge events cannot be updated')

    def test_update_event_forbidden(self) -> None:
        """Test case for update_event with 403 Forbidden response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        update_body = EventUpdate(suspect=True)
        mock_pool.expect_request(
            'PATCH',
            self.get_event_path(event_id),
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            body='{"suspect": true}',
            response_status_code=403,
            response_data_file='errors/403_secret_api_key_required.json',
        )

        with self.assertRaises(ForbiddenException) as context:
            self.api.update_event(event_id, update_body)

        self.assertEqual(context.exception.status, 403)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.SECRET_API_KEY_REQUIRED)

    def test_update_event_not_found(self) -> None:
        """Test case for update_event with 404 Not Found response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = 'nonexistent_event_id'
        update_body = EventUpdate(suspect=True)
        mock_pool.expect_request(
            'PATCH',
            self.get_event_path(event_id),
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            body='{"suspect": true}',
            response_status_code=404,
            response_data_file='errors/404_event_not_found.json',
        )

        with self.assertRaises(NotFoundException) as context:
            self.api.update_event(event_id, update_body)

        self.assertEqual(context.exception.status, 404)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.EVENT_NOT_FOUND)

    def test_update_event_conflict(self) -> None:
        """Test case for update_event with 409 Conflict response"""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        event_id = '0000000000000.XXXXX'
        update_body = EventUpdate(suspect=True)
        mock_pool.expect_request(
            'PATCH',
            self.get_event_path(event_id),
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            body='{"suspect": true}',
            response_status_code=409,
            response_data_file='errors/409_state_not_ready.json',
        )

        with self.assertRaises(ConflictException) as context:
            self.api.update_event(event_id, update_body)

        self.assertEqual(context.exception.status, 409)
        self.assertIsInstance(context.exception.data, ErrorResponse)
        self.assertEqual(context.exception.data.error.code, ErrorCode.STATE_NOT_READY)
