import unittest

from fingerprint_server_sdk import (
    Configuration,
    __version__,
)
from fingerprint_server_sdk.api.fingerprint_api import FingerprintApi
from fingerprint_server_sdk.configuration import Region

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
