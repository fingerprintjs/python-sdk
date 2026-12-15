import json
import unittest
from pathlib import Path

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
    """Shared setup for FingerprintApi unit tests"""

    def setUp(self) -> None:
        configuration = Configuration(api_key=API_KEY, region=REGION)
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
