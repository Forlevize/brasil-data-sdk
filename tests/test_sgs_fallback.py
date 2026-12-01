import io
import unittest
from urllib.error import HTTPError
from unittest.mock import patch
from brasil_data import BCB, APIError
from brasil_data._http import _parse_sgs_csv


class SGSFallbackTests(unittest.TestCase):
    @patch("brasil_data.bcb.get_sgs_csv")
    @patch("brasil_data.bcb.get_json")
    def test_fallback_preserves_query(self, get, csv_get):
        err = APIError("HTTP 304")
        err.__cause__ = HTTPError("https://example.com", 304, "", {}, io.BytesIO())
        get.side_effect = err
        csv_get.return_value = [{"data": "01/01/2025", "valor": "12.25"}]
        self.assertEqual(BCB().selic_target(), csv_get.return_value)
        csv_get.assert_called_once_with(BCB.BASE + ".432/dados/ultimos/1", {"formato": "json"}, timeout=20)

    @patch("brasil_data.bcb.get_sgs_csv")
    @patch("brasil_data.bcb.get_json")
    def test_no_fallback_on_other_error(self, get, csv_get):
        get.side_effect = APIError("other error")
        with self.assertRaises(APIError):
            BCB().selic_target()
        csv_get.assert_not_called()

    def test_csv(self):
        data = io.BytesIO(b'data;valor\r\n"01/01/2025";"12,25"\r\n')
        self.assertEqual(_parse_sgs_csv(data), [{"data": "01/01/2025", "valor": "12.25"}])

    def test_invalid_csv(self):
        with self.assertRaises(ValueError):
            _parse_sgs_csv(io.BytesIO(b"<html>error</html>"))
