import unittest
from unittest.mock import patch
from brasil_data import IBGE, BCB


class ClientTests(unittest.TestCase):
    @patch('brasil_data.ibge.get_json')
    def test_states(self, get):
        get.return_value = [{"sigla": "SP"}]
        self.assertEqual(IBGE().states(), [{"sigla": "SP"}])
        get.assert_called_once_with(IBGE.BASE + '/estados', timeout=20)

    @patch('brasil_data.ibge.get_json')
    def test_municipalities(self, get):
        IBGE().municipalities('sp')
        get.assert_called_once_with(IBGE.BASE + '/estados/SP/municipios', timeout=20)

    @patch('brasil_data.ibge.get_json')
    def test_municipality(self, get):
        IBGE().municipality(3550308)
        get.assert_called_once_with(IBGE.BASE + '/municipios/3550308', timeout=20)

    def test_invalid_uf(self):
        with self.assertRaises(ValueError):
            IBGE().municipalities('XX')

    def test_invalid_municipality(self):
        with self.assertRaises(ValueError):
            IBGE().municipality('123')

    @patch('brasil_data.bcb.get_json')
    def test_series_last(self, get):
        BCB().series(11, last=5)
        get.assert_called_once_with(BCB.BASE + '.11/dados/ultimos/5', {'formato': 'json'}, timeout=20)

    @patch('brasil_data.bcb.get_json')
    def test_series_dates(self, get):
        BCB().series(11, start='2025-01-01', end='2025-01-31')
        get.assert_called_once_with(BCB.BASE + '.11/dados', {'formato': 'json', 'dataInicial': '01/01/2025', 'dataFinal': '31/01/2025'}, timeout=20)

    def test_invalid_series_options(self):
        for kwargs in ({}, {'last': 0}, {'last': 5, 'start': '2025-01-01'}, {'start': '2025-02-01', 'end': '2025-01-01'}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                BCB().series(11, **kwargs)
