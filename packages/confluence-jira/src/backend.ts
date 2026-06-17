/**
 * Backend for the confluence-jira MCP server.
 *
 * Tool handlers call this `Backend` interface, never the Atlassian REST API
 * directly. The default `MockBackend` is in-memory and deterministic, so the
 * server runs offline and is unit-testable. A real implementation wraps the
 * Confluence/Jira REST APIs behind the same interface.
 */

export interface Page {
  id: string;
  title: string;
  content: string;
  space: string;
}

export interface Issue {
  key: string;
  summary: string;
  status: string;
  type: string;
}

export interface Backend {
  searchPages(query: string): Page[];
  readPage(id: string): Page | null;
  createPage(space: string, title: string, content: string): Page;
  searchIssues(text: string): Issue[];
  createIssue(project: string, summary: string, type: string): Issue;
  transitionIssue(key: string, status: string): Issue;
}

export class MockBackend implements Backend {
  private pages = new Map<string, Page>();
  private issues = new Map<string, Issue>();
  private pageSeq = 0;
  private issueSeq = new Map<string, number>();

  constructor() {
    this.seedPage("ENG", "Onboarding Guide", "How to set up the dev environment.");
    this.seedPage("ENG", "Release Process", "How we cut and ship a release.");
    this.seedIssue("ENG", "Flaky integration test", "Bug");
  }

  private seedPage(space: string, title: string, content: string): void {
    const id = `page-${++this.pageSeq}`;
    this.pages.set(id, { id, title, content, space });
  }

  private seedIssue(project: string, summary: string, type: string): Issue {
    const n = (this.issueSeq.get(project) ?? 0) + 1;
    this.issueSeq.set(project, n);
    const issue: Issue = { key: `${project}-${n}`, summary, status: "To Do", type };
    this.issues.set(issue.key, issue);
    return issue;
  }

  searchPages(query: string): Page[] {
    const q = query.toLowerCase();
    return [...this.pages.values()].filter(
      (p) =>
        p.title.toLowerCase().includes(q) || p.content.toLowerCase().includes(q),
    );
  }

  readPage(id: string): Page | null {
    return this.pages.get(id) ?? null;
  }

  createPage(space: string, title: string, content: string): Page {
    const id = `page-${++this.pageSeq}`;
    const page: Page = { id, title, content, space };
    this.pages.set(id, page);
    return page;
  }

  searchIssues(text: string): Issue[] {
    const q = text.toLowerCase();
    return [...this.issues.values()].filter((i) =>
      i.summary.toLowerCase().includes(q),
    );
  }

  createIssue(project: string, summary: string, type: string): Issue {
    return this.seedIssue(project, summary, type);
  }

  transitionIssue(key: string, status: string): Issue {
    const issue = this.issues.get(key);
    if (!issue) {
      throw new Error(`issue ${key} not found`);
    }
    issue.status = status;
    return issue;
  }
}

export function getBackend(): Backend {
  // A real deployment switches on env (Atlassian base URL + token) to a REST backend.
  return new MockBackend();
}
