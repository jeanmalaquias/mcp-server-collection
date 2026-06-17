/** Tool definitions for the confluence-jira server (Zod-typed inputs). */

import { z } from "zod";
import type { Backend } from "./backend.js";

export interface ToolResult {
  content: { type: "text"; text: string }[];
  // Match the SDK's CallToolResult, which carries an open index signature.
  [key: string]: unknown;
}

export interface ToolDef {
  name: string;
  description: string;
  schema: z.ZodRawShape;
  handler: (args: Record<string, unknown>) => Promise<ToolResult>;
}

function text(value: unknown): ToolResult {
  return { content: [{ type: "text", text: JSON.stringify(value, null, 2) }] };
}

/** Build the tool set bound to a backend. */
export function makeTools(backend: Backend): ToolDef[] {
  return [
    {
      name: "search_pages",
      description:
        "Search Confluence pages by text. Call to find documentation before reading or creating.",
      schema: { query: z.string().describe("Free-text search query") },
      handler: async ({ query }) =>
        text(backend.searchPages(query as string)),
    },
    {
      name: "read_page",
      description: "Read a Confluence page by id. Call after search_pages to get full content.",
      schema: { id: z.string().describe("Page id, e.g. page-1") },
      handler: async ({ id }) => text(backend.readPage(id as string)),
    },
    {
      name: "create_page",
      description: "Create a Confluence page. Call to publish new documentation.",
      schema: {
        space: z.string().describe("Space key, e.g. ENG"),
        title: z.string(),
        content: z.string(),
      },
      handler: async ({ space, title, content }) =>
        text(
          backend.createPage(space as string, title as string, content as string),
        ),
    },
    {
      name: "search_issues",
      description: "Search Jira issues by summary text. Call to find work before creating or transitioning.",
      schema: { text: z.string().describe("Text to match in issue summaries") },
      handler: async ({ text: q }) => text(backend.searchIssues(q as string)),
    },
    {
      name: "create_issue",
      description: "Create a Jira issue. Call to file a bug, task, or story.",
      schema: {
        project: z.string().describe("Project key, e.g. ENG"),
        summary: z.string(),
        type: z.string().describe("Issue type, e.g. Bug, Task, Story"),
      },
      handler: async ({ project, summary, type }) =>
        text(
          backend.createIssue(project as string, summary as string, type as string),
        ),
    },
    {
      name: "transition_issue",
      description: "Move a Jira issue to a new status. Call to progress work (e.g. to 'In Progress' or 'Done').",
      schema: {
        key: z.string().describe("Issue key, e.g. ENG-1"),
        status: z.string().describe("Target status"),
      },
      handler: async ({ key, status }) =>
        text(backend.transitionIssue(key as string, status as string)),
    },
  ];
}
