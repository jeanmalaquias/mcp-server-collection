# Deployment

## stdio (local / Claude Desktop)

The default. The client launches the server as a subprocess and speaks MCP over
stdin/stdout. Trust is the launching process; no network auth. See
[examples/claude-desktop-config](../examples/claude-desktop-config).

## HTTP (remote / multi-tenant)

Run the server over Streamable HTTP / SSE for remote clients:

- **Python**: `MCP_TRANSPORT=http python -m <pkg>.server` (FastMCP serves
  Streamable HTTP).
- **TypeScript**: front the server with `StreamableHTTPServerTransport` behind
  the bearer-token check in `auth.ts`.

Put the HTTP endpoint behind TLS and a bearer/OAuth2 check (unauthenticated →
401). Resolve **downstream backend** credentials (Atlassian token, AWS role, DB
DSN, Azure key) **per request/tenant** — never bake them into the image.

## Publishing

- **npm** (TS): tag `ts-v*` → `publish-npm.yml` builds, tests, and publishes with
  provenance (`NPM_TOKEN` secret).
- **PyPI** (Py): tag `py-v*` → `publish-pypi.yml` builds each package and
  publishes via Trusted Publishing (OIDC, no stored token).

## Containerizing

Each server is a small process. A minimal image: install the package, expose the
HTTP port, set `MCP_TRANSPORT=http`, run the module / `dist/server.js`. Scale
horizontally; servers are stateless (state lives in the downstream backend).
