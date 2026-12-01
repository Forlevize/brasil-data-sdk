# Brasil Data SDK

Lightweight, unofficial Python SDK for Brazilian public data. No third-party runtime dependencies or API keys for the current endpoints.

SDK Python não oficial para acessar dados públicos brasileiros. Atualmente suporta a API de Localidades do IBGE e séries SGS do Banco Central.

## Quick start / Como começar

Python 3.10+. Install from the source checkout (not yet published to PyPI):

```bash
python -m pip install .
```

```python
from brasil_data import IBGE, BCB

ibge = IBGE()
print(ibge.states())
print(ibge.municipalities("SP"))
print(ibge.municipality(3550308))

bcb = BCB()
print(bcb.series(11, last=5))
print(bcb.series(11, start="2025-01-01", end="2025-01-31"))
```

Returns the upstream JSON payload without changing units or values. Check the SGS metadata for units and frequency. Upstream limits apply; daily series may require short date intervals. API failures raise `APIError`.

## Sources / Fontes

- [IBGE Localidades](https://servicodados.ibge.gov.br/api/docs/localidades)
- [Banco Central — Dados Abertos](https://dadosabertos.bcb.gov.br/)

The MIT license covers SDK code only, not upstream data. Consult each source's terms and attribution requirements. This is an independent project and not affiliated with government agencies.

## Development / Desenvolvimento

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

Tests use mocked responses. Live API behavior must be checked separately. Issues and contributions are welcome; please include reproducible examples and tests.
