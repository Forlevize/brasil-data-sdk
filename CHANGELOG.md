# Changelog

## 0.3.1 (2026-12-01)
- Add date-bounded Selic lookup to avoid presenting future SGS observations as current.
- Offload blocking upstream requests to worker threads so MCP tools do not block the event loop.
- Expose configurable PNCP page size and page coverage; discourage unrequested bulk pagination.
- Add regression tests for historical Selic, MCP responsiveness and pagination.

## 0.3.0 (2026-12-01)
- Add an optional local MCP server for AI assistants with seven read-only tools.
- Include source metadata, bounded requests, and minimized company and procurement responses.
- Add MCP stdio integration tests and documentation; keep the core SDK dependency-free.

## 0.2.4 (2026-12-01)
- PNCP publication queries now request 10 results by default, with configurable page size (10–50) and a 60-second socket timeout.
- Distinguish connection, DNS, TLS, timeout, malformed response and transport errors.

## 0.2.3 (2026-12-01)
- On persistent HTTP 304 from SGS JSON, try the same query in CSV format and normalize its fields to the existing response shape.
- Validate CSV columns, dates and numeric values; do not synthesize missing observations.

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
