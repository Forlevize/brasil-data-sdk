# Changelog

## 0.2.2 (2026-12-01)
- Retry unexpected HTTP 304 once with explicit cache revalidation headers; never fabricate a response body.
- Add tests for recovery and persistent HTTP 304.

## 0.2.1 (2026-12-01)
- Fixed missing `/api` prefix in BrasilAPI CEP and CNPJ URLs.
- Regression tests now assert absolute provider URLs independently of client configuration.
- Updated installation instructions for PyPI.

## 0.2.0 (2026-12-01)
- Added BrasilAPI CNPJ and CEP clients.
- Added PNCP publication search with pagination and geographic filters.
- Added authenticated parliamentary amendments client.
- Added named SGS economic indicator methods.
- Added HTTP 204 support and non-redirected authentication headers.
- Added unit tests for the new clients.

## 0.1.0
- Initial IBGE and BCB clients.
