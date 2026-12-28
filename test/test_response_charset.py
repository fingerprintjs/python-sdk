import unittest

import urllib3

from fingerprint_server_sdk.api_client import ApiClient
from fingerprint_server_sdk.api_response import ApiResponse
from fingerprint_server_sdk.configuration import Configuration
from fingerprint_server_sdk.rest import RESTResponse


class TestResponseCharset(unittest.TestCase):
    def test_response_charset(self) -> None:
        cases = (
            ('text/plain; charset="iso-8859-1"', 'latin-1'),
            ('text/plain; Charset=iso-8859-1', 'latin-1'),
            ('text/plain; note="charset=iso-8859-1"', 'utf-8'),
            ('text/plain; charset=iso-8859-1', 'latin-1'),
            ('text/plain', 'utf-8'),
        )
        client = ApiClient(Configuration(api_key='test'))
        for content_type, encoding in cases:
            with self.subTest(content_type=content_type):
                body = 'caf\u00e9'.encode(encoding)
                response = RESTResponse(
                    urllib3.HTTPResponse(
                        body=body, status=200, headers={'Content-Type': content_type}
                    )
                )
                response.read()
                result: ApiResponse[str] = client.response_deserialize(response, {'200': 'str'})
                self.assertEqual(result.data, 'caf\u00e9')
                self.assertEqual(result.raw_data, body)
