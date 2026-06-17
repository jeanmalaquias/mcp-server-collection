/** Tool definitions for the hotel-crm server (Zod-typed inputs). */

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

export function makeTools(backend: Backend): ToolDef[] {
  return [
    {
      name: "search_reservations",
      description:
        "Find reservations by guest name, guest id, or hotel. Call to locate a stay.",
      schema: { query: z.string().describe("Guest name, guest id, or hotel name") },
      handler: async ({ query }) =>
        text(backend.searchReservations(query as string)),
    },
    {
      name: "get_guest_profile",
      description:
        "Fetch a guest's CRM profile (loyalty tier, lifetime stays). Call to personalize service.",
      schema: { guestId: z.string().describe("CRM guest id, e.g. g-1") },
      handler: async ({ guestId }) =>
        text(backend.getGuestProfile(guestId as string)),
    },
    {
      name: "list_loyalty_rewards",
      description:
        "List loyalty rewards available at a tier. Call to offer redemptions a guest qualifies for.",
      schema: {
        tier: z.string().describe("Loyalty tier: Member, Silver, Gold, or Platinum"),
      },
      handler: async ({ tier }) => text(backend.listLoyaltyRewards(tier as string)),
    },
  ];
}
