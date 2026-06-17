# @mcpc/hotel-crm (MCP server)

Reservations, guest profiles, and loyalty rewards over MCP, backed by an
**anonymized in-memory mock CRM** — fully portable, no real data. Implement the
`Backend` interface to connect a real CRM/PMS.

## Tools

| Tool | Input | Description |
|------|-------|-------------|
| `search_reservations` | `query` | Find reservations by guest name, guest id, or hotel |
| `get_guest_profile` | `guestId` | Loyalty tier + lifetime stays for a guest |
| `list_loyalty_rewards` | `tier` | Rewards available at a loyalty tier |

Inputs validated with **Zod**; HTTP transport guarded by a bearer token.

## Run

```bash
pnpm install
pnpm --filter @mcpc/hotel-crm build
node packages/hotel-crm/dist/server.js   # stdio (mock CRM)
```

## Claude Desktop

```json
{
  "mcpServers": {
    "hotel-crm": {
      "command": "node",
      "args": ["/abs/path/packages/hotel-crm/dist/server.js"]
    }
  }
}
```
