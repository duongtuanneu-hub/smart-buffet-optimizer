import { useSyncExternalStore } from "react";

/**
 * Screens live behind `#`, which browsers never send to a server. An address may name a restaurant
 * and a ticket, never anything about the diner (D-56).
 */
export type Route =
  | { screen: "home" | "restaurants" | "about" | "missing" }
  | { screen: "restaurant" | "menu"; restaurant: string }
  | { screen: "profile" | "result" | "what-if" | "compare"; restaurant: string; tier: string };

const TICKET = {
  "ho-so": "profile",
  "ket-qua": "result",
  "thu-thay-doi": "what-if",
  "so-sanh": "compare",
} as const;
type TicketScreen = (typeof TICKET)[keyof typeof TICKET];

export function parse(hash: string): Route {
  const [first, restaurant, second, tier, last, extra] = hash.replace(/^#?\/?/, "").split("/");
  if (!first) return { screen: "home" };
  if (first === "gioi-thieu" && !restaurant) return { screen: "about" };
  if (first !== "nha-hang") return { screen: "missing" };
  if (!restaurant) return { screen: "restaurants" };
  if (!second) return { screen: "restaurant", restaurant };
  if (second === "thuc-don" && !tier) return { screen: "menu", restaurant };
  const screen = TICKET[last as keyof typeof TICKET] as TicketScreen | undefined;
  if (second === "ve" && tier && screen && !extra) return { screen, restaurant, tier };
  return { screen: "missing" };
}

export const to = {
  home: "#/",
  about: "#/gioi-thieu",
  restaurants: "#/nha-hang",
  restaurant: (id: string) => `#/nha-hang/${id}`,
  menu: (id: string) => `#/nha-hang/${id}/thuc-don`,
  ticket: (id: string, tier: string, screen: TicketScreen) => {
    const slug = Object.entries(TICKET).find(([, name]) => name === screen)?.[0] ?? "";
    return `#/nha-hang/${id}/ve/${tier}/${slug}`;
  },
};

export const go = (address: string) => {
  window.location.hash = address;
};

const subscribe = (notify: () => void) => {
  window.addEventListener("hashchange", notify);
  return () => window.removeEventListener("hashchange", notify);
};

export const useHash = () => useSyncExternalStore(subscribe, () => window.location.hash);
