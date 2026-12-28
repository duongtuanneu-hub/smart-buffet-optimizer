import { createContext, type ReactNode, useContext, useMemo, useState } from "react";
import type { AdviceIn, Allergen, EatingStyle, Restaurant, TicketIn } from "@/api/client";

/** Who is eating. Lives in memory only and is gone when the page closes (D-56). */
export interface Diner {
  capacity: number;
  allergens: Allergen[];
  style: EatingStyle;
}

/** What the diner said about one restaurant's dishes, and what the restaurant answered. */
export interface AtRestaurant {
  avoided: string[];
  stars: Record<string, number>;
  answered: NonNullable<AdviceIn["answered"]>;
  precooked: boolean;
  maxPortions: number | null;
}

export const CAPACITY = { min: 150, max: 800, step: 10 };
export const NEW_DINER: Diner = { capacity: 450, allergens: [], style: "balanced" };
const NOTHING: AtRestaurant = {
  avoided: [],
  stars: {},
  answered: [],
  precooked: false,
  maxPortions: null,
};

interface Session {
  /**
   * The diner has gone through the profile since the page opened. A reload forgets the allergies,
   * so without this a result would come back with the very dishes they had ruled out.
   */
  confirmed: boolean;
  confirm: () => void;
  diner: Diner;
  change: (part: Partial<Diner>) => void;
  at: (restaurant: string) => AtRestaurant;
  changeAt: (restaurant: string, part: Partial<AtRestaurant>) => void;
  forget: () => void;
}

const Context = createContext<Session | null>(null);

export function SessionProvider({ children }: { children: ReactNode }) {
  const [diner, setDiner] = useState(NEW_DINER);
  const [places, setPlaces] = useState<Record<string, AtRestaurant>>({});
  const [confirmed, setConfirmed] = useState(false);
  const session = useMemo<Session>(
    () => ({
      confirmed,
      confirm: () => setConfirmed(true),
      diner,
      change: (part) => setDiner((old) => ({ ...old, ...part })),
      at: (id) => places[id] ?? NOTHING,
      changeAt: (id, part) =>
        setPlaces((old) => ({ ...old, [id]: { ...(old[id] ?? NOTHING), ...part } })),
      forget: () => {
        setDiner(NEW_DINER);
        setPlaces({});
        setConfirmed(false);
      },
    }),
    [diner, places, confirmed],
  );
  return <Context value={session}>{children}</Context>;
}

export function useSession(): Session {
  const session = useContext(Context);
  if (!session) throw new Error("useSession needs a SessionProvider");
  return session;
}

/** The restaurant's general answers in words. `counts`: the calculation uses it. */
export function answersOf(place: AtRestaurant): { topic: AtRestaurant["answered"][number]; text: string; counts: boolean }[] {
  const texts: Record<string, string> = {
    precooked: place.precooked ? "hàng hấp sẵn" : "hàng sống",
    portion_limit: place.maxPortions
      ? `tối đa ${place.maxPortions} phần mỗi món`
      : "không giới hạn số phần",
    price_includes: "vé gồm những gì",
  };
  return place.answered.flatMap((topic) => {
    const text = texts[topic];
    return text ? [{ topic, text, counts: topic !== "price_includes" }] : [];
  });
}

/** The request body. Dishes deleted since are left out: the API refuses unknown ones. */
export function ticketOf(
  restaurant: Restaurant,
  tier: string,
  diner: Diner,
  place: AtRestaurant,
): TicketIn {
  const known = new Set(restaurant.dishes.map((dish) => dish.id));
  return {
    restaurant_id: restaurant.id,
    tier_id: tier,
    style: diner.style,
    profile: {
      capacity_g: diner.capacity,
      allergens: diner.allergens,
      avoided_dish_ids: place.avoided.filter((id) => known.has(id)),
      stars: Object.fromEntries(Object.entries(place.stars).filter(([id]) => known.has(id))),
    },
    assumptions: { precooked: place.precooked, max_portions: place.maxPortions },
  };
}

/** Everything that decides which dishes may appear. A result of another scope is never shown. */
export const safetyScope = (restaurant: Restaurant, body: TicketIn) =>
  JSON.stringify([
    body.tier_id,
    body.profile.allergens,
    body.profile.avoided_dish_ids,
    restaurant,
  ]);
