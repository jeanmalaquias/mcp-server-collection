/**
 * hotel-crm MCP server (anonymized mock CRM).
 *
 * Exposes reservation lookup, guest profiles, and loyalty rewards over MCP.
 * Runs on stdio by default; tool logic lives behind the `Backend` interface and
 * is unit-tested via the mock backend.
 */

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { getBackend, type Backend } from "./backend.js";
import { makeTools } from "./tools.js";

export function buildServer(backend: Backend = getBackend()): McpServer {
  const server = new McpServer({ name: "hotel-crm", version: "0.1.0" });
  for (const tool of makeTools(backend)) {
    server.tool(tool.name, tool.description, tool.schema, tool.handler);
  }
  return server;
}

export async function main(): Promise<void> {
  const server = buildServer();
  await server.connect(new StdioServerTransport());
}

if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((err) => {
    console.error(err);
    process.exit(1);
  });
}
