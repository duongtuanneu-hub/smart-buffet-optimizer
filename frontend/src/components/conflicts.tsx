import { useState } from "react";
import { api, ApiError, type Conflict, type DishIn } from "@/api/client";
import { nameKey } from "@/lib/format";
import { ALLERGENS } from "@/lib/labels";
import { Button } from "./ui/button";
import { Choice } from "./ui/choice";
import { Field } from "./ui/field";

const CHANGED: Record<string, string> = {
  name: "tên",
  group: "nhóm món",
  classification_confirmed: "nhóm món được xác nhận",
  price_per_kg: "giá",
  precooked_price_per_kg: "giá chế biến sẵn",
  portion_g: "khối lượng phần",
  edible_ratio: "phần ăn được",
  max_portions: "số phần tối đa",
  allergens: "điều đã biết về dị ứng",
  tier_ids: "hạng vé có món này",
};

type Action = "skip" | "update" | "create";
interface Decision {
  action: Action;
  name: string;
}

/** Saves dishes. Returns the collisions instead of throwing when there are any (D-57). */
export async function saveOrAsk(restaurant: string, dishes: DishIn[]): Promise<Conflict[]> {
  try {
    await api.saveDishes(restaurant, dishes);
    return [];
  } catch (error) {
    if (error instanceof ApiError && error.code === "duplicate_dishes") return error.conflicts;
    throw error;
  }
}

/** The diner decides for each dish that already exists; nothing is replaced silently. */
export function Conflicts({
  dishes,
  conflicts,
  existingNames,
  saving,
  onDecided,
}: {
  dishes: DishIn[];
  conflicts: Conflict[];
  existingNames: string[];
  saving: boolean;
  onDecided: (dishes: DishIn[]) => void;
}) {
  const [decisions, setDecisions] = useState<Record<number, Decision>>({});
  const [checked, setChecked] = useState(false);
  const decide = (index: number, part: Partial<Decision>) =>
    setDecisions((old) => ({
      ...old,
      [index]: { ...(old[index] ?? { action: "skip", name: "" }), ...part },
    }));
  const taken = new Set([...existingNames, ...dishes.map((dish) => dish.name)].map(nameKey));

  const problem = (index: number): string | undefined => {
    const decision = decisions[index];
    if (decision?.action !== "create") return undefined;
    if (!decision.name.trim()) return "Nhập tên khác cho món mới.";
    const twice = Object.entries(decisions).some(
      ([other, d]) =>
        Number(other) !== index && d.action === "create" && nameKey(d.name) === nameKey(decision.name),
    );
    return taken.has(nameKey(decision.name)) || twice ? "Tên này đã có. Chọn tên khác." : undefined;
  };
  const open = conflicts.filter((c) => !decisions[c.index] || problem(c.index));

  return (
    <div>
      <p>
        {conflicts.length} món trùng tên với món đã có. Chưa có gì được lưu. Chọn cách xử lý cho từng
        món:
      </p>
      {conflicts.length > 1 && (
        <Button
          look="quiet"
          className="mt-1 px-0"
          onClick={() => conflicts.forEach((c) => decide(c.index, { action: "skip" }))}
        >
          Giữ món cũ cho tất cả
        </Button>
      )}
      <ul className="mt-3">
        {conflicts.map((conflict) => {
          const decision = decisions[conflict.index];
          return (
            <li key={conflict.index} className="border-t border-line py-4">
              <Choice<Action>
                label={conflict.existing_name}
                options={[
                  { value: "skip", name: "Giữ món cũ" },
                  // Without an id it repeats an earlier line of the same file: nothing to update.
                  ...(conflict.existing_dish_id
                    ? [{ value: "update" as const, name: "Cập nhật món cũ" }]
                    : []),
                  { value: "create", name: "Tạo món khác tên" },
                ]}
                value={decision?.action ?? null}
                onChange={(action) => decide(conflict.index, { action })}
              />
              {decision?.action === "update" && (
                <p className="mt-2 text-sm">
                  {conflict.would_change.length
                    ? `Sẽ đổi: ${conflict.would_change.map((f) => CHANGED[f] ?? f).join(", ")}.`
                    : "Không có gì khác với món cũ."}
                  {conflict.answers_to_ask_again.length > 0 && (
                    <strong className="block text-below">
                      Phải hỏi lại nhà hàng về:{" "}
                      {conflict.answers_to_ask_again.map((g) => ALLERGENS[g]).join(", ")}.
                    </strong>
                  )}
                </p>
              )}
              {decision?.action === "create" && (
                <div className="mt-3">
                  <Field
                    label="Tên món mới"
                    value={decision.name}
                    maxLength={200}
                    problem={checked ? problem(conflict.index) : undefined}
                    onChange={(event) => decide(conflict.index, { name: event.target.value })}
                  />
                </div>
              )}
            </li>
          );
        })}
      </ul>
      {checked && open.length > 0 && (
        <p role="alert" className="mb-3 text-below">
          Còn {open.length} món chưa chọn xong.
        </p>
      )}
      <Button
        disabled={saving}
        onClick={() => {
          setChecked(true);
          if (open.length) return;
          onDecided(
            dishes.map((dish, index) => {
              const decision = decisions[index];
              if (!decision) return dish;
              return {
                ...dish,
                on_duplicate: decision.action,
                new_name: decision.action === "create" ? decision.name : null,
              };
            }),
          );
        }}
      >
        Lưu theo lựa chọn này
      </Button>
    </div>
  );
}
