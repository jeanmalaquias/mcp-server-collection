import { describe, expect, it } from "vitest";
import { MockBackend } from "../src/backend";
import { makeTools } from "../src/tools";
import { isAuthorized } from "../src/auth";

async function call(name: string, args: Record<string, unknown>) {
  const t = makeTools(new MockBackend()).find((t) => t.name === name)!;
  const result = await t.handler(args);
  return JSON.parse(result.content[0].text);
}

describe("hotel-crm backend", () => {
  it("registers the three expected tools", () => {
    expect(makeTools(new MockBackend()).map((t) => t.name).sort()).toEqual([
      "get_guest_profile",
      "list_loyalty_rewards",
      "search_reservations",
    ]);
  });

  it("searches reservations by hotel and by guest name", async () => {
    expect((await call("search_reservations", { query: "harbor" })).length).toBe(1);
    expect((await call("search_reservations", { query: "ada" })).length).toBe(1);
    expect((await call("search_reservations", { query: "nobody" })).length).toBe(0);
  });

  it("gets a guest profile and null for unknown", async () => {
    expect((await call("get_guest_profile", { guestId: "g-1" })).tier).toBe("Gold");
    expect(await call("get_guest_profile", { guestId: "g-x" })).toBeNull();
  });

  it("lists rewards gated by tier", async () => {
    const member = await call("list_loyalty_rewards", { tier: "Member" });
    const gold = await call("list_loyalty_rewards", { tier: "Gold" });
    expect(member.length).toBe(1);
    expect(gold.length).toBe(3);
    // Unknown tier falls back to base access.
    expect((await call("list_loyalty_rewards", { tier: "??" })).length).toBe(1);
  });
});

describe("http auth", () => {
  it("validates bearer tokens", () => {
    expect(isAuthorized("Bearer t", "t")).toBe(true);
    expect(isAuthorized("Bearer x", "t")).toBe(false);
    expect(isAuthorized(undefined, "t")).toBe(false);
    expect(isAuthorized("Bearer t", undefined)).toBe(false);
  });
});
