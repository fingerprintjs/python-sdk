import json
import unittest
from pathlib import Path
from urllib.parse import urlencode

from fingerprint_server_sdk import (
    Configuration,
    __version__,
)
from fingerprint_server_sdk.api.fingerprint_api import FingerprintApi
from fingerprint_server_sdk.configuration import Region
from test.mock_pool_manager import MockPoolManager

API_KEY = '<secret-api-key>'
REGION = Region.US


class ApiTestBase(unittest.TestCase):
    """Shared setup and path helpers for FingerprintApi unit tests"""

    def setUp(self) -> None:
        configuration = Configuration(api_key=API_KEY, region=REGION)
        self.integration_info = ('ii', f'fingerprint-pro-server-python-sdk/{__version__}')
        self.request_headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {API_KEY}',
            'Accept': 'application/json',
            'User-Agent': f'fingerprint-pro-server-python-sdk/{__version__}',
        }
        self.api = FingerprintApi(configuration)

    def tearDown(self) -> None:
        del self.api

    @staticmethod
    def get_event_path(event_id, region: Region = Region.US):
        base = Configuration.get_host(region)
        return f'{base}/events/{event_id}'

    @staticmethod
    def get_search_events_path(params: dict, region: Region = Region.US):
        base = Configuration.get_host(region)
        url = f'{base}/events'
        if not params:
            return url

        query_param_pairs: list[tuple[str, str]] = []
        for k, v in params.items():
            if v is None:
                continue
            if isinstance(v, (list, tuple)):
                for item in v:
                    if item is None:
                        continue
                    query_param_pairs.append((k, str(item)))
            else:
                query_param_pairs.append((k, str(v)))

        return f'{url}?{urlencode(query_param_pairs, doseq=True)}' if query_param_pairs else url

    @staticmethod
    def delete_visitor_path(visitor_id, region: Region = Region.US):
        base = Configuration.get_host(region)
        return f'{base}/visitors/{visitor_id}'

    @staticmethod
    def api_path(path: str, region: Region = Region.US) -> str:
        return f'{Configuration.get_host(region)}{path}'

    @staticmethod
    def read_mock(path: str) -> dict:
        mock_file = Path(__file__).resolve().parent / 'mocks' / path
        return json.loads(mock_file.read_text(encoding='utf-8'))

    def mock_request(self, method: str, path: str, **kwargs) -> MockPoolManager:
        """Install a mock pool expecting one request to `path`; kwargs go to expect_request."""
        mock_pool = MockPoolManager(self)
        self.api.api_client.rest_client.pool_manager = mock_pool
        mock_pool.expect_request(
            method,
            self.api_path(path),
            headers=self.request_headers,
            preload_content=True,
            timeout=None,
            **kwargs,
        )
        return mock_pool
