import io
import unittest
from urllib.error import HTTPError
from unittest.mock import MagicMock, patch
from brasil_data import APIError
from brasil_data._http import get_json


def not_modified():
    return HTTPError("https://example.com", 304, "Not Modified", {}, io.BytesIO())


class HTTPTests(unittest.TestCase):
    @patch("brasil_data._http.urlopen")
    def test_retry_304(self, open_url):
        response = MagicMock()
        response.__enter__.return_value.status = 200
        response.__enter__.return_value.read.return_value = b'[{"valor": "1"}]'
        open_url.side_effect = [not_modified(), response]
        self.assertEqual(get_json("https://example.com"), [{"valor": "1"}])
        self.assertEqual(open_url.call_count, 2)
        retry = open_url.call_args.args[0]
        self.assertIn("no-cache", retry.get_header("Cache-control"))

    @patch("brasil_data._http.urlopen")
    def test_persistent_304(self, open_url):
        open_url.side_effect = [not_modified(), not_modified()]
        with self.assertRaisesRegex(APIError, "HTTP 304"):
            get_json("https://example.com")
        self.assertEqual(open_url.call_count, 2)
