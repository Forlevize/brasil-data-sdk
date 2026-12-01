import unittest
from unittest.mock import patch
from brasil_data import BCB, APIError


class SelicAsOfTests(unittest.TestCase):
    @patch.object(BCB, "series")
    def test_future_excluded_and_sorted(self, series):
        series.return_value = [
            {"data": "09/12/2025", "valor": "13.75"},
            {"data": "01/12/2025", "valor": "15.00"},
            {"data": "30/11/2025", "valor": "15.00"}
        ]
        result = BCB().selic_as_of(as_of="2025-12-01")
        self.assertEqual(result, [{"data": "01/12/2025", "valor": "15.00"}])
        series.assert_called_once_with(432, start="2025-11-15", end="2025-12-01")

    @patch.object(BCB, "series", return_value=[{"data": "09/12/2025", "valor": "13.75"}])
    def test_no_eligible_data(self, series):
        with self.assertRaises(APIError):
            BCB().selic_as_of(as_of="2025-12-01")

    def test_future_as_of_rejected(self):
        with self.assertRaises(ValueError):
            BCB().selic_as_of(as_of="9999-01-01")
