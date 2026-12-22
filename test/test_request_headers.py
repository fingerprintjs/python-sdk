from io import BytesIO
from unittest.mock import patch

import pytest
from urllib3 import HTTPResponse

from fingerprint_server_sdk import Configuration
from fingerprint_server_sdk.api.fingerprint_api import FingerprintApi


@pytest.mark.parametrize('name', ['X-Request-ID', 'x-request-id'])
def test_request_header_overrides_default_for_one_call(name: str) -> None:
    api = FingerprintApi(Configuration(api_key='test'))
    client = api.api_client
    client.set_default_header('X-Request-ID', 'default')
    client.set_default_header('Accept', 'application/vnd.example+json')

    overrides = {name: 'override', 'accept': 'application/json'}
    with patch.object(client.rest_client.pool_manager, 'request') as request:
        request.side_effect = [
            HTTPResponse(status=204, body=BytesIO(), preload_content=False) for _ in range(2)
        ]
        api.delete_visitor_data('visitor', _headers=overrides)
        api.delete_visitor_data('visitor')

    assert overrides == {name: 'override', 'accept': 'application/json'}
    assert request.call_count == 2
    for call, expected in zip(request.call_args_list, ['override', 'default']):
        headers = call.kwargs['headers']
        assert [v for k, v in headers.items() if k.lower() == 'x-request-id'] == [expected]
        accept = 'application/json' if expected == 'override' else 'application/vnd.example+json'
        assert [v for k, v in headers.items() if k.lower() == 'accept'] == [accept]
        assert headers['User-Agent'] == client.user_agent
