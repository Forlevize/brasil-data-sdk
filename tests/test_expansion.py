import unittest
from unittest.mock import patch, MagicMock
from brasil_data import BrasilAPI, BCB, PNCP, Transparency
from brasil_data._http import get_json


class ExpansionTests(unittest.TestCase):
    @patch("brasil_data.brasilapi.get_json")
    def test_cnpj(self, get):
        BrasilAPI().cnpj("19.131.243/0001-97")
        get.assert_called_once_with("https://brasilapi.com.br/api/cnpj/v1/19131243000197", timeout=20)

    @patch("brasil_data.brasilapi.get_json")
    def test_alphanumeric_cnpj(self, get):
        BrasilAPI().cnpj("AB.CDE.FGH/IJKL-12")
        get.assert_called_once_with("https://brasilapi.com.br/api/cnpj/v1/ABCDEFGHIJKL12", timeout=20)

    @patch("brasil_data.brasilapi.get_json")
    def test_cep(self, get):
        BrasilAPI().cep("01310-930")
        get.assert_called_once_with("https://brasilapi.com.br/api/cep/v1/01310930", timeout=20)

    def test_bad_identifiers(self):
        for method, value in [(BrasilAPI().cep, "123"), (BrasilAPI().cep, 1310930), (BrasilAPI().cnpj, "bad")]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                method(value)

    @patch("brasil_data.pncp.get_json")
    def test_pncp(self, get):
        PNCP().publications("2025-01-01", "2025-01-07", 6, uf="sp", municipality=3550308, page=2)
        get.assert_called_once_with(PNCP.BASE + "/contratacoes/publicacao",
            {"dataInicial": "20250101", "dataFinal": "20250107", "codigoModalidadeContratacao": 6,
             "pagina": 2, "tamanhoPagina": 10, "uf": "SP", "codigoMunicipioIbge": "3550308"}, timeout=60)

    def test_pncp_invalid(self):
        for args, kwargs in [
            (("2025-01-07", "2025-01-01", 6), {}),
            (("2025-01-01", "2025-01-07", 6), {"uf": "XX"}),
            (("2025-01-01", "2025-01-07", 6), {"page": 0}),
            (("2025-01-01", "2025-01-07", 6), {"page_size": 51}),
            (("2025-01-01", "2025-01-07", 6), {"page_size": 9}),
        ]:
            with self.subTest(args=args, kwargs=kwargs), self.assertRaises(ValueError):
                PNCP().publications(*args, **kwargs)

    @patch.object(BCB, "series")
    def test_indicators(self, series):
        for method, code in [(BCB().selic_target, 432), (BCB().ipca, 433), (BCB().usd_brl, 1)]:
            method(last=3)
            series.assert_called_with(code, last=3)

    @patch.dict("os.environ", {"PORTAL_TRANSPARENCIA_API_KEY": "test-token"})
    @patch("brasil_data.transparency.get_json")
    def test_transparency(self, get):
        Transparency().amendments(year=2025, page=2)
        get.assert_called_once_with(Transparency.BASE + "/emendas",
            {"pagina": 2, "ano": 2025}, timeout=20, headers={"chave-api-dados": "test-token"})

    @patch.dict("os.environ", {}, clear=True)
    def test_missing_key(self):
        with self.assertRaises(ValueError):
            Transparency()

    @patch("brasil_data._http.urlopen")
    def test_no_content(self, urlopen):
        response = urlopen.return_value.__enter__.return_value
        response.status = 204
        self.assertIsNone(get_json("https://example.com"))

    @patch("brasil_data._http.urlopen")
    def test_key_not_redirected(self, urlopen):
        urlopen.return_value.__enter__.return_value.status = 204
        get_json("https://example.com", headers={"chave-api-dados": "test-token"})
        req = urlopen.call_args.args[0]
        self.assertEqual(req.unredirected_hdrs["Chave-api-dados"], "test-token")
        self.assertNotIn("Chave-api-dados", req.headers)
