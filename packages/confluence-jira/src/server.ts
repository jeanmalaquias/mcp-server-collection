/**
 * confluence-jira MCP server.
 *
 * Exposes read/write Confluence + Jira tools over MCP. Runs on stdio by default
 * (Claude Desktop, local agents). Tool logic lives behind the `Backend`
 * interface and is unit-tested via the mock backend.
 */

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { getBackend, type Backend } from "./backend.js";
import { makeTools } from "./tools.js";

export function buildServer(backend: Backend = getBackend()): McpServer {
  const server = new McpServer({ name: "confluence-jira", version: "0.1.0" });
  for (const tool of makeTools(backend)) {
    server.tool(tool.name, tool.description, tool.schema, tool.handler);
  }
  return server;
}

export async function main(): Promise<void> {
  const server = buildServer();
  await server.connect(new StdioServerTransport());
}

// Run when invoked directly (stdio entry point).
if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((err) => {
    console.error(err);
    process.exit(1);
  });
}
