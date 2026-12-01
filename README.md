# Brasil Data SDK

Lightweight, unofficial Python SDK for Brazilian public data. The core SDK has no third-party runtime dependencies; MCP support is optional. Only the Transparency client requires an API key.

SDK Python não oficial para acessar dados públicos brasileiros. Suporta IBGE, Banco Central, BrasilAPI, PNCP e Portal da Transparência.

## Quick start / Como começar

Python 3.10+. Install from PyPI:

```bash
python -m pip install brasil-data-sdk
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

Returns the upstream JSON payload without changing units or values. Check the SGS metadata for units and frequency. Upstream limits apply; daily series may require short date intervals. API failures raise `APIError`. If SGS returns persistent HTTP 304 for JSON, the SDK attempts the same query using CSV; values remain strings, with decimal commas normalized to dots.

## Companies, addresses and public procurement / Empresas, endereços e licitações

```python
from brasil_data import BrasilAPI, PNCP, BCB

br = BrasilAPI()
print(br.cnpj("19.131.243/0001-97"))
print(br.cep("01310-930"))

# Published electronic auctions (modality 6), one page
page = PNCP(timeout=60).publications("2025-01-01", "2025-01-07", 6, uf="SP", page_size=10)
print(page)

bcb = BCB()
print(bcb.selic_as_of())  # latest observation no later than today, annual percentage
print(bcb.ipca(last=12))   # monthly percentage changes
print(bcb.usd_brl())       # selling exchange rate
```

CNPJ format accepts alphanumeric registrations (last two positions must be digits). The SDK does not verify check digits. PNCP returns the original pagination envelope or None for HTTP 204; increment page as required. `page_size` defaults to 10 (allowed range 10–50); the socket timeout defaults to 60 seconds. For slow upstream queries, try a shorter date range. A timeout is not an empty result. Respect source limits, do not assume a published tender is still open, and avoid unnecessary collection of personal data returned by upstream services.

## Federal transparency / Transparência federal

Obtain a key from the [official registration page](https://portaldatransparencia.gov.br/api-de-dados/cadastrar-email) and set the environment variable `PORTAL_TRANSPARENCIA_API_KEY`. Never commit the key.

```python
from brasil_data import Transparency

print(Transparency().amendments(year=2025, page=1))
```

## MCP — AI assistants / Assistentes de IA

Connect Claude Desktop, Claude Code, Cursor or another compatible MCP host to Brazilian public data using the optional local server. See the [MCP setup guide](docs/mcp.md).

```bash
python -m pip install "brasil-data-sdk[mcp]>=0.3.1"
```

The server exposes read-only tools with source information and bounded queries. No hosted service or AI API key is required. The Transparency tool requires a separate government API key and has not yet been verified against the live service.

## Sources / Fontes

- [IBGE Localidades](https://servicodados.ibge.gov.br/api/docs/localidades)
- [Banco Central — Dados Abertos](https://dadosabertos.bcb.gov.br/)
- [BrasilAPI (community project)](https://brasilapi.com.br/docs)
- [PNCP consultation API](https://pncp.gov.br/api/consulta/swagger-ui/index.html)
- [Portal da Transparência](https://api.portaldatransparencia.gov.br/swagger-ui/index.html)

The MIT license covers SDK code only, not upstream data. Consult each source's terms and attribution requirements. This is an independent project and not affiliated with government agencies.

## Development / Desenvolvimento

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

Tests use mocked responses. Live API behavior must be checked separately. Issues and contributions are welcome; please include reproducible examples and tests.
