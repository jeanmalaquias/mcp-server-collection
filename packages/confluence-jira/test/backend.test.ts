import { describe, expect, it } from "vitest";
import { MockBackend } from "../src/backend";
import { makeTools } from "../src/tools";
import { isAuthorized } from "../src/auth";

type Tools = ReturnType<typeof makeTools>;

function tool(tools: Tools, name: string) {
  const t = tools.find((t) => t.name === name);
  if (!t) throw new Error(`tool ${name} not found`);
  return t;
}

async function call(tools: Tools, name: string, args: Record<string, unknown>) {
  const result = await tool(tools, name).handler(args);
  return JSON.parse(result.content[0].text);
}

describe("confluence-jira backend", () => {
  it("registers the six expected tools", () => {
    const names = makeTools(new MockBackend()).map((t) => t.name).sort();
    expect(names).toEqual([
      "create_issue",
      "create_page",
      "read_page",
      "search_issues",
      "search_pages",
      "transition_issue",
    ]);
  });

  it("searches and reads pages", async () => {
    const tools = makeTools(new MockBackend());
    const hits = await call(tools, "search_pages", { query: "release" });
    expect(hits.length).toBe(1);
    const page = await call(tools, "read_page", { id: hits[0].id });
    expect(page.title).toBe("Release Process");
  });

  it("returns null reading a missing page", async () => {
    expect(await call(makeTools(new MockBackend()), "read_page", { id: "nope" })).toBeNull();
  });

  it("creates a page", async () => {
    const page = await call(makeTools(new MockBackend()), "create_page", {
      space: "ENG",
      title: "New Doc",
      content: "body",
    });
    expect(page.id).toMatch(/^page-/);
    expect(page.space).toBe("ENG");
  });

  it("creates, searches, and transitions an issue", async () => {
    const tools = makeTools(new MockBackend()); // one shared backend for the flow
    const created = await call(tools, "create_issue", {
      project: "ENG",
      summary: "Login bug on mobile",
      type: "Bug",
    });
    expect(created.status).toBe("To Do");
    const found = await call(tools, "search_issues", { text: "login" });
    expect(found.length).toBeGreaterThan(0);
    const moved = await call(tools, "transition_issue", {
      key: created.key,
      status: "In Progress",
    });
    expect(moved.status).toBe("In Progress");
  });

  it("throws transitioning a missing issue", async () => {
    const tools = makeTools(new MockBackend());
    await expect(
      tool(tools, "transition_issue").handler({ key: "X-999", status: "Done" }),
    ).rejects.toThrow(/not found/);
  });
});

describe("http auth", () => {
  it("accepts a correct bearer token", () => {
    expect(isAuthorized("Bearer secret", "secret")).toBe(true);
  });
  it("rejects wrong, missing, or unconfigured tokens", () => {
    expect(isAuthorized("Bearer wrong", "secret")).toBe(false);
    expect(isAuthorized(undefined, "secret")).toBe(false);
    expect(isAuthorized("secret", "secret")).toBe(false);
    expect(isAuthorized("Bearer secret", undefined)).toBe(false);
  });
});
