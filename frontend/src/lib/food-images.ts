import credits from "@/data/food-images.json";
import { nameKey } from "./format";

const files = import.meta.glob<string>("../assets/food/*.webp", {
  eager: true,
  query: "?url",
  import: "default",
});

const byName = new Map(credits.map((credit) => [nameKey(credit.dish), credit]));

/**
 * A photo only for a dish of exactly the name it was reviewed for. Matching by id or by a similar
 * name could show a renamed dish as something else, which misleads people with an allergy.
 */
export function photoOf(dishName: string) {
  const credit = byName.get(nameKey(dishName));
  if (!credit) return null;
  const small = files[`../assets/food/${credit.id}-v1-240.webp`];
  const large = files[`../assets/food/${credit.id}-v1-720.webp`];
  return small && large ? { small, large } : null;
}

export { credits };
