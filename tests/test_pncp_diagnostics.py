import io
import unittest
from urllib.error import URLError
from unittest.mock import MagicMock, patch
from brasil_data import APIError, PNCP
from brasil_data._http import get_json


class DiagnosticsTests(unittest.TestCase):
    @patch("brasil_data.pncp.get_json")
    def test_page_size(self, get):
        PNCP(timeout=90).publications("2025-01-01", "2025-01-01", 6, page_size=20)
        self.assertEqual(get.call_args.args[1]["tamanhoPagina"], 20)
        self.assertEqual(get.call_args.kwargs["timeout"], 90)

    @patch("brasil_data._http.urlopen")
    def test_timeout(self, open_url):
        open_url.side_effect = TimeoutError()
        with self.assertRaisesRegex(APIError, "Timeout reading response"):
            get_json("https://example.com", timeout=2)

    @patch("brasil_data._http.urlopen")
    def test_connection_timeout(self, open_url):
        open_url.side_effect = URLError(TimeoutError())
        with self.assertRaisesRegex(APIError, "Timeout connecting"):
            get_json("https://example.com", timeout=2)

    @patch("brasil_data._http.urlopen")
    def test_malformed_response(self, open_url):
        response = open_url.return_value.__enter__.return_value
        response.status = 200
        response.read.return_value = b"<html>upstream error</html>"
        with self.assertRaisesRegex(APIError, "Invalid response format"):
            get_json("https://example.com")
