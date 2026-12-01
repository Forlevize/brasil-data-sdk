"""Official Brazilian public procurement consultation API."""
from ._http import get_json
from .ibge import IBGE
from ._validation import iso_date, positive, cnpj_code


class PNCP:
    BASE = "https://pncp.gov.br/api/consulta/v1"

    def __init__(self, *, timeout=60):
        self.timeout = timeout

    def publications(self, start, end, modality, *, uf=None, municipality=None, cnpj=None, page=1, page_size=10):
        """Return one page of purchases published during an inclusive date range."""
        first, last = iso_date(start), iso_date(end)
        if first > last:
            raise ValueError("start cannot be after end")
        if type(page_size) is not int or not 10 <= page_size <= 50:
            raise ValueError("page_size must be an integer from 10 to 50")
        params = {
            "dataInicial": first.strftime("%Y%m%d"),
            "dataFinal": last.strftime("%Y%m%d"),
            "codigoModalidadeContratacao": positive(modality, "modality"),
            "pagina": positive(page, "page"),
            "tamanhoPagina": page_size,
        }
        if uf is not None:
            if not isinstance(uf, str) or uf.upper() not in IBGE.STATES:
                raise ValueError("uf must be a valid Brazilian state abbreviation")
            params["uf"] = uf.upper()
        if municipality is not None:
            code = str(municipality)
            if len(code) != 7 or not code.isascii() or not code.isdigit():
                raise ValueError("municipality must be a seven-digit IBGE code")
            params["codigoMunicipioIbge"] = code
        if cnpj is not None:
            params["cnpj"] = cnpj_code(cnpj)
        return get_json(f"{self.BASE}/contratacoes/publicacao", params, timeout=self.timeout)
