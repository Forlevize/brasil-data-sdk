from ._http import get_json


class IBGE:
    """Read geographic data from the IBGE Localidades API."""
    BASE = "https://servicodados.ibge.gov.br/api/v1/localidades"
    STATES = frozenset("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())

    def __init__(self, *, timeout=20):
        self.timeout = timeout

    def states(self):
        return get_json(f"{self.BASE}/estados", timeout=self.timeout)

    def municipalities(self, state=None):
        path = "municipios"
        if state is not None:
            if not isinstance(state, str) or state.upper() not in self.STATES:
                raise ValueError("state must be a valid two-letter Brazilian UF")
            path = f"estados/{state.upper()}/municipios"
        return get_json(f"{self.BASE}/{path}", timeout=self.timeout)

    def municipality(self, code):
        code = str(code)
        if len(code) != 7 or not code.isascii() or not code.isdigit():
            raise ValueError("municipality code must have seven ASCII digits")
        return get_json(f"{self.BASE}/municipios/{code}", timeout=self.timeout)
