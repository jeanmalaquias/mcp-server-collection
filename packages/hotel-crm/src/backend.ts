/**
 * Backend for the hotel-crm MCP server (anonymized, mock-only).
 *
 * This server ships with an in-memory mock CRM so it is fully portable and
 * contains no real data. Tool handlers call this `Backend` interface; a real
 * deployment implements it against an actual CRM/PMS behind the same shape.
 */

export interface Reservation {
  id: string;
  guestId: string;
  hotel: string;
  checkIn: string;
  checkOut: string;
  status: string;
}

export interface GuestProfile {
  id: string;
  name: string;
  tier: string;
  lifetimeStays: number;
}

export interface Reward {
  id: string;
  name: string;
  pointsCost: number;
  minTier: string;
}

export interface Backend {
  searchReservations(query: string): Reservation[];
  getGuestProfile(guestId: string): GuestProfile | null;
  listLoyaltyRewards(tier: string): Reward[];
}

const TIER_RANK: Record<string, number> = { Member: 0, Silver: 1, Gold: 2, Platinum: 3 };

export class MockBackend implements Backend {
  private guests = new Map<string, GuestProfile>([
    ["g-1", { id: "g-1", name: "Ada Traveler", tier: "Gold", lifetimeStays: 24 }],
    ["g-2", { id: "g-2", name: "Liam Nomad", tier: "Silver", lifetimeStays: 8 }],
  ]);

  private reservations: Reservation[] = [
    { id: "r-1", guestId: "g-1", hotel: "Harbor Grand", checkIn: "2026-07-01", checkOut: "2026-07-04", status: "confirmed" },
    { id: "r-2", guestId: "g-2", hotel: "Cedar Lodge", checkIn: "2026-08-12", checkOut: "2026-08-14", status: "confirmed" },
  ];

  private rewards: Reward[] = [
    { id: "rw-1", name: "Late checkout", pointsCost: 500, minTier: "Member" },
    { id: "rw-2", name: "Room upgrade", pointsCost: 2000, minTier: "Silver" },
    { id: "rw-3", name: "Suite night award", pointsCost: 8000, minTier: "Gold" },
    { id: "rw-4", name: "Airport transfer", pointsCost: 12000, minTier: "Platinum" },
  ];

  searchReservations(query: string): Reservation[] {
    const q = query.toLowerCase();
    return this.reservations.filter((r) => {
      const guest = this.guests.get(r.guestId);
      return (
        r.hotel.toLowerCase().includes(q) ||
        r.guestId.toLowerCase() === q ||
        (guest?.name.toLowerCase().includes(q) ?? false)
      );
    });
  }

  getGuestProfile(guestId: string): GuestProfile | null {
    return this.guests.get(guestId) ?? null;
  }

  listLoyaltyRewards(tier: string): Reward[] {
    const rank = TIER_RANK[tier] ?? 0;
    return this.rewards.filter((r) => (TIER_RANK[r.minTier] ?? 0) <= rank);
  }
}

export function getBackend(): Backend {
  return new MockBackend();
}
