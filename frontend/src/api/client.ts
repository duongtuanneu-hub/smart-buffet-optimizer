import createClient from "openapi-fetch";
import type { components, paths } from "./schema";

type Schemas = components["schemas"];
export type Restaurant = Schemas["RestaurantOut"];
export type RestaurantSummary = Schemas["RestaurantSummaryOut"];
export type Tier = Schemas["TierOut"];
export type Dish = Schemas["DishOut"];
export type DishIn = Schemas["DishIn"];
export type DishPatch = Schemas["DishPatch"];
export type DishGroup = Schemas["DishGroup"];
export type Allergen = Schemas["AllergenGroup"];
export type AllergenAnswer = Schemas["AllergenAnswerIn"]["status"];
export type Conflict = Schemas["ConflictOut"];
export type CsvPreview = Schemas["CsvPreviewOut"];
export type Evaluation = Schemas["EvaluationOut"];
export type Advice = Schemas["AdviceOut"];
export type Question = Schemas["QuestionOut"];
export type StyleSummary = Schemas["StyleSummaryOut"];
export type EatingStyle = Schemas["EatingStyle"];
export type Verdict = Schemas["Verdict"];
export type TicketIn = Schemas["EvaluationsIn"];
export type AdviceIn = Schemas["AdviceIn"];
export type Comparison = Schemas["ComparisonOut"];
export type WhatIf = Schemas["WhatIfOut"];
export type Changes = Schemas["ChangesIn"];
type ErrorBody = Schemas["ErrorOut"];

/** What went wrong, in the API's own terms. `code` is "network" when nothing answered. */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    readonly field: string | null = null,
    readonly conflicts: Conflict[] = [],
  ) {
    super(code);
  }
}

const http = createClient<paths>({ baseUrl: "/" });

async function answer<T>(
  call: Promise<{ data?: T; error?: unknown; response: Response }>,
): Promise<T> {
  let result;
  try {
    result = await call;
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    throw new ApiError(0, "network");
  }
  if (result.response.ok) return result.data as T;
  const detail = (result.error as Partial<ErrorBody> | undefined)?.error;
  throw new ApiError(
    result.response.status,
    detail?.code ?? "http_error",
    detail?.field ?? null,
    detail?.conflicts ?? [],
  );
}

type Signal = AbortSignal | undefined;
const at = (restaurant_id: string) => ({ path: { restaurant_id } });
const atDish = (restaurant_id: string, dish_id: string) => ({ path: { restaurant_id, dish_id } });

export const api = {
  restaurants: (offset = 0, signal?: Signal) =>
    answer(
      http.GET("/api/v1/restaurants", { params: { query: { limit: 100, offset } }, signal }),
    ),
  restaurant: (id: string, signal?: Signal) =>
    answer(http.GET("/api/v1/restaurants/{restaurant_id}", { params: at(id), signal })),
  createRestaurant: (name: string) =>
    answer(http.POST("/api/v1/restaurants", { body: { name } })),
  createTier: (id: string, body: Schemas["TierIn"]) =>
    answer(http.POST("/api/v1/restaurants/{restaurant_id}/tiers", { params: at(id), body })),
  saveDishes: (id: string, dishes: DishIn[]) =>
    answer(
      http.POST("/api/v1/restaurants/{restaurant_id}/dishes", { params: at(id), body: { dishes } }),
    ),
  updateDish: (id: string, dish: string, body: DishPatch) =>
    answer(
      http.PATCH("/api/v1/restaurants/{restaurant_id}/dishes/{dish_id}", {
        params: atDish(id, dish),
        body,
      }),
    ),
  deleteDish: (id: string, dish: string) =>
    answer(
      http.DELETE("/api/v1/restaurants/{restaurant_id}/dishes/{dish_id}", {
        params: atDish(id, dish),
      }),
    ),
  /** The name and group go along, so an answer never sticks to a dish that has changed. */
  recordAllergen: (id: string, dish: Dish, group: Allergen, status: AllergenAnswer) =>
    answer(
      http.PUT("/api/v1/restaurants/{restaurant_id}/dishes/{dish_id}/allergens/{group}", {
        params: { path: { restaurant_id: id, dish_id: dish.id, group } },
        body: { status, asked_name: dish.name, asked_group: dish.group },
      }),
    ),
  previewCsv: (file: File) =>
    answer(
      http.POST("/api/v1/menu-previews/csv", {
        // The contract types an upload as text; the browser sends the file itself.
        body: { file: file as unknown as string },
        bodySerializer: () => {
          const form = new FormData();
          form.append("file", file);
          return form;
        },
      }),
    ),
  advice: (body: AdviceIn, signal?: Signal) =>
    answer(http.POST("/api/v1/advice", { body, signal })),
  evaluations: (body: TicketIn, signal?: Signal) =>
    answer(http.POST("/api/v1/evaluations", { body, signal })),
  compare: (body: TicketIn, other_tier_id: string, signal?: Signal) =>
    answer(http.POST("/api/v1/comparisons", { body: { ...body, other_tier_id }, signal })),
  whatIf: (body: TicketIn, changes: Changes, signal?: Signal) =>
    answer(http.POST("/api/v1/what-ifs", { body: { ...body, changes }, signal })),
};
