import { describe, expect, it } from "vitest";
import type { Restaurant } from "@/api/client";
import { patchOf, read } from "@/components/dish-form";
import { photoOf } from "./food-images";
import { estimate, fold, parseNumber, parsePrice, price, signed } from "./format";
import { parse, to } from "./router";
import { NEW_DINER, safetyScope, ticketOf } from "./session";

describe("numbers", () => {
  it("writes money the Vietnamese way and rounds only estimates", () => {
    expect(price(674_999)).toBe("674.999đ");
    expect(estimate(674_499)).toBe("674.000đ");
    expect(signed(-1_200)).toBe("−1.000đ");
  });
  it("reads typed numbers and refuses what is not one", () => {
    expect(parsePrice("1.250.000 đ")).toBe(1_250_000);
    for (const wrong of ["", "0", "-5", "12,5", "abc", "1e9"]) expect(parsePrice(wrong)).toBeNull();
    expect(parseNumber("62,5")).toBe(62.5);
    expect(parseNumber("1.250")).toBe(1250); // as the app writes it, not 1.25
    expect(parseNumber("1.25")).toBe(1.25);
    for (const wrong of ["", "0", "-1", "1,2,3"]) expect(parseNumber(wrong)).toBeNull();
  });
  it("searches without accents", () => {
    expect(fold("Đậu phụ Ghẹ")).toBe("dau phu ghe");
  });
});

describe("addresses", () => {
  it("go there and back", () => {
    expect(parse(to.ticket("a", "b", "compare"))).toEqual({
      screen: "compare",
      restaurant: "a",
      tier: "b",
    });
    expect(parse("")).toEqual({ screen: "home" });
    expect(parse(to.menu("a"))).toEqual({ screen: "menu", restaurant: "a" });
    for (const wrong of ["#/x", "#/nha-hang/a/ve/b", "#/nha-hang/a/ve/b/xoa", "#/nha-hang/a/x"])
      expect(parse(wrong)).toEqual({ screen: "missing" });
  });
});

describe("photos", () => {
  it("belong to the exact dish only", () => {
    expect(photoOf("sashimi  cá hồi")).not.toBeNull();
    expect(photoOf("Sashimi cá hồi sốt đậu phộng")).toBeNull();
    expect(photoOf("Cua hấp bia")).toBeNull();
  });
});

const restaurant = {
  id: "r",
  name: "R",
  is_sample: false,
  tiers: [],
  dishes: [{ id: "a" }, { id: "b" }],
} as unknown as Restaurant;
const place = {
  avoided: ["a", "gone"],
  stars: { b: 5, gone: 1 },
  answered: [],
  precooked: false,
  maxPortions: null,
};

describe("the request", () => {
  it("leaves out dishes that were deleted", () => {
    const body = ticketOf(restaurant, "t", NEW_DINER, place);
    expect(body.profile.avoided_dish_ids).toEqual(["a"]);
    expect(body.profile.stars).toEqual({ b: 5 });
  });
  it("gets a new scope with allergies, avoided dishes and the menu, not with capacity", () => {
    const scope = (diner = NEW_DINER, where = place, menu = restaurant) =>
      safetyScope(menu, ticketOf(menu, "t", diner, where));
    expect(scope({ ...NEW_DINER, capacity: 800 })).toBe(scope());
    expect(scope({ ...NEW_DINER, allergens: ["fish"] })).not.toBe(scope());
    expect(scope(NEW_DINER, { ...place, avoided: ["b"] })).not.toBe(scope());
    expect(scope(NEW_DINER, place, { ...restaurant, dishes: [] })).not.toBe(scope());
  });
});

const form = {
  name: "Ghẹ",
  group: "crustacean" as const,
  price: "769000",
  precooked: "349000",
  portion: "125",
  edible: "35",
  max: "",
  tiers: ["t"],
};

describe("the dish form", () => {
  it("sends only what changed, so an untouched price keeps its source", () => {
    const now = { ...form, portion: "130" };
    const result = read(now);
    if ("problems" in result) throw new Error("should be valid");
    expect(patchOf(form, now, result.values)).toEqual({ portion_g: 130 });
  });
  it("can confirm a group that was already right", () => {
    const before = { ...form, confirmed: false };
    const now = { ...form, confirmed: true };
    const result = read(now);
    if ("problems" in result) throw new Error("should be valid");
    expect(patchOf(before, now, result.values)).toEqual({ group: "crustacean" });
  });
  it("erases an emptied box and never sends a zero", () => {
    const now = { ...form, price: "", edible: "" };
    const result = read(now);
    if ("problems" in result) throw new Error("should be valid");
    expect(patchOf(form, now, result.values)).toEqual({ price_per_kg: null, edible_ratio: 1 });
    expect(read({ ...form, price: "0", max: "1,5", edible: "101" })).toEqual({
      problems: {
        price: expect.any(String),
        max: expect.any(String),
        edible: expect.any(String),
      },
    });
  });
});
