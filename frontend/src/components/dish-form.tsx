import { useEffect, useRef, useState } from "react";
import {
  api,
  ApiError,
  type Allergen,
  type AllergenAnswer,
  type Conflict,
  type Dish,
  type DishGroup,
  type DishIn,
  type DishPatch,
  type Restaurant,
} from "@/api/client";
import { day, nameKey, parseNumber, parsePrice } from "@/lib/format";
import {
  ALLERGEN_ORDER,
  ALLERGENS,
  ANSWERS,
  CONFIDENCE,
  explain,
  GROUP_ORDER,
  GROUPS,
} from "@/lib/labels";
import { Conflicts, saveOrAsk } from "./conflicts";
import { Button } from "./ui/button";
import { Dialog } from "./ui/dialog";
import { Check, Field, Select } from "./ui/field";
import { Fold } from "./ui/fold";

interface Form {
  name: string;
  group: DishGroup | "";
  price: string;
  precooked: string;
  portion: string;
  edible: string;
  max: string;
  tiers: string[];
  /** Somebody agreed that the group is right. Until then the dish is left out. */
  confirmed?: boolean;
}
type Problems = Partial<Record<keyof Form, string>>;

const text = (value: number | null | undefined) =>
  value == null ? "" : String(value).replace(".", ",");

function formOf(restaurant: Restaurant, dish?: Dish): Form {
  if (!dish) {
    const tiers = restaurant.tiers.map((tier) => tier.id);
    return { name: "", group: "", price: "", precooked: "", portion: "", edible: "", max: "", tiers };
  }
  return {
    name: dish.name,
    group: dish.group,
    price: text(dish.price?.price_per_kg),
    precooked: text(dish.precooked_price?.price_per_kg),
    portion: text(dish.portion_g),
    edible: text(Math.round(dish.edible_ratio * 1000) / 10),
    max: text(dish.max_portions),
    tiers: restaurant.tiers.filter((t) => t.dish_ids.includes(dish.id)).map((t) => t.id),
    confirmed: dish.classification_confirmed,
  };
}

interface Values {
  name: string;
  group: DishGroup;
  price_per_kg: number | null;
  precooked_price_per_kg: number | null;
  portion_g: number | null;
  edible_ratio: number | null;
  max_portions: number | null;
  tier_ids: string[];
}

/** Checks what was typed. An empty box means "unknown", and is never sent as 0. */
export function read(form: Form): { values: Values } | { problems: Problems } {
  const problems: Problems = {};
  const number = (key: "price" | "precooked" | "portion" | "edible" | "max", max: number, hint: string) => {
    const typed = form[key];
    if (!typed.trim()) return null;
    const money = key === "price" || key === "precooked";
    const value = money ? parsePrice(typed) : parseNumber(typed);
    const whole = key !== "max" || Number.isInteger(value);
    if (value === null || value > max || !whole) problems[key] = hint;
    return value;
  };
  if (!form.name.trim()) problems.name = "Nhập tên món.";
  if (!form.group) problems.group = "Chọn nhóm món.";
  const edible = number("edible", 100, "Nhập phần trăm từ 1 đến 100.");
  const values = {
    name: form.name,
    group: form.group as DishGroup,
    price_per_kg: number("price", 1e9, "Nhập giá bằng số, ví dụ 365000."),
    precooked_price_per_kg: number("precooked", 1e9, "Nhập giá bằng số, ví dụ 349000."),
    portion_g: number("portion", 5000, "Nhập số gram, tối đa 5000."),
    edible_ratio: edible === null ? null : edible / 100,
    max_portions: number("max", 100, "Nhập số nguyên từ 1 đến 100."),
    tier_ids: form.tiers,
  };
  return Object.keys(problems).length ? { problems } : { values };
}

/**
 * Only what the person changed. An untouched price keeps its source, and an emptied box becomes
 * null, which erases on purpose.
 */
export function patchOf(before: Form, now: Form, values: Values): DishPatch {
  const patch: DishPatch = {};
  if (now.name !== before.name) patch.name = values.name;
  if (now.group !== before.group || now.confirmed !== before.confirmed) patch.group = values.group;
  if (now.price !== before.price) patch.price_per_kg = values.price_per_kg;
  if (now.precooked !== before.precooked)
    patch.precooked_price_per_kg = values.precooked_price_per_kg;
  if (now.portion !== before.portion) patch.portion_g = values.portion_g;
  if (now.max !== before.max) patch.max_portions = values.max_portions;
  // This one always has a value: empty means that all of it can be eaten.
  if (now.edible !== before.edible) patch.edible_ratio = values.edible_ratio ?? 1;
  if ([...now.tiers].sort().join() !== [...before.tiers].sort().join())
    patch.tier_ids = values.tier_ids;
  return patch;
}

export function DishForm({
  restaurant,
  dish: opened,
  onClose,
  onSaved,
}: {
  restaurant: Restaurant;
  dish?: Dish;
  onClose: () => void;
  onSaved: (message: string) => void;
}) {
  // Saving takes several requests. After a failure half way, the next try starts from what is kept.
  const [dish, setDish] = useState(opened);
  const kept = useRef(false);
  const patching = useRef(false);
  const [before, setBefore] = useState(() => formOf(restaurant, opened));
  const [form, setForm] = useState(before);
  const [answers, setAnswers] = useState<Partial<Record<Allergen, AllergenAnswer>>>({});
  const [problems, setProblems] = useState<Problems>({});
  const [failure, setFailure] = useState<string>();
  const [asked, setAsked] = useState<{ dishes: DishIn[]; conflicts: Conflict[] }>();
  const [saving, setSaving] = useState(false);
  const fields = useRef<HTMLFormElement>(null);
  const close = () => (kept.current ? onSaved(`Đã lưu một phần của ${form.name.trim()}.`) : onClose());

  // A problem may sit in a closed section, where nobody would see why nothing happens.
  useEffect(() => {
    const wrong = fields.current?.querySelector<HTMLElement>('[aria-invalid="true"]');
    const section = wrong?.closest("details");
    if (section) section.open = true;
    wrong?.focus();
  }, [problems]);

  const change = (part: Partial<Form>) => {
    const next = { ...form, ...part };
    // Another name or group is another question: an answer given for the old dish must not follow.
    if (nameKey(next.name) !== nameKey(form.name) || next.group !== form.group) setAnswers({});
    setForm(next);
    setProblems({});
  };
  const input = (key: "name" | "price" | "precooked" | "portion" | "edible" | "max") => ({
    value: form[key],
    problem: problems[key],
    autoComplete: "off",
    onChange: (event: { target: { value: string } }) => change({ [key]: event.target.value }),
  });
  const renamed = dish && (nameKey(form.name) !== nameKey(dish.name) || form.group !== dish.group);

  /** `work` gives the message to show, or nothing when there is a question to answer first. */
  async function run(work: () => Promise<string | undefined>) {
    setSaving(true);
    setFailure(undefined);
    patching.current = false;
    try {
      const message = await work();
      if (message) return onSaved(message);
    } catch (error) {
      if (error instanceof ApiError && error.code === "conflict" && patching.current && renamed)
        setProblems({ name: "Nhà hàng đã có món tên này." });
      else setFailure(explain(error) + (kept.current ? " Phần trước đó đã lưu." : ""));
    }
    setSaving(false);
  }

  const create = (dishes: DishIn[]) =>
    run(async () => {
      const conflicts = await saveOrAsk(restaurant.id, dishes);
      if (conflicts.length) {
        setAsked({ dishes, conflicts });
        return undefined;
      }
      const [saved] = dishes;
      if (saved?.on_duplicate === "skip") return `Giữ nguyên món cũ ${saved.name}, không lưu gì mới.`;
      if (saved?.on_duplicate === "update") return `Đã cập nhật ${saved.name}.`;
      return `Đã lưu ${(saved?.new_name ?? saved?.name ?? "").trim()}.`;
    });

  function submit() {
    const result = read(form);
    if ("problems" in result) return setProblems(result.problems);
    if (!dish) return void create([result.values]);
    void run(async () => {
      const patch = patchOf(before, form, result.values);
      let current = dish;
      const keep = (now: Dish) => {
        current = now;
        kept.current = true;
        setDish(now);
        setBefore(form);
      };
      if (Object.keys(patch).length) {
        patching.current = true;
        keep(await api.updateDish(restaurant.id, dish.id, patch));
        patching.current = false;
      }
      // After the patch: a new name drops old answers, so these belong to the dish as it is now.
      // They were given for the dish on screen. Should it have another name by now, the server refuses.
      const { name, group: dishGroup } = result.values;
      const refused: string[] = [];
      for (const group of ALLERGEN_ORDER) {
        const answer = answers[group];
        const known = current.allergens[group];
        if (!answer || known === answer) continue;
        if (known === "contains") refused.push(ALLERGENS[group]);
        else
          keep(
            await api.recordAllergen(
              restaurant.id,
              { ...current, name, group: dishGroup },
              group,
              answer,
            ),
          );
      }
      const saved = `Đã lưu ${form.name.trim()}.`;
      return refused.length
        ? `${saved} Không ghi câu trả lời về ${refused.join(", ")}: món đã biết là có chất này.`
        : saved;
    });
  }

  if (asked) {
    return (
      <Dialog title="Món này đã có" onClose={onClose} busy={saving}>
        {failure && (
          <p role="alert" className="mb-4 text-below">
            {failure}
          </p>
        )}
        <Conflicts
          key={JSON.stringify(asked.conflicts)}
          dishes={asked.dishes}
          conflicts={asked.conflicts}
          existingNames={restaurant.dishes.map((d) => d.name)}
          saving={saving}
          onDecided={(dishes) => void create(dishes)}
        />
      </Dialog>
    );
  }
  return (
    <Dialog title={opened ? `Sửa ${opened.name}` : "Thêm món"} onClose={close} busy={saving}>
      <form
        ref={fields}
        noValidate
        className="grid gap-5"
        onSubmit={(event) => {
          event.preventDefault();
          submit();
        }}
      >
        <Field label="Tên món" maxLength={200} {...input("name")} />
        <div>
          <Select
            label="Nhóm món"
            value={form.group}
            problem={problems.group}
            onChange={(event) => change({ group: event.target.value as DishGroup })}
          >
            <option value="" disabled>
              Chọn nhóm
            </option>
            {GROUP_ORDER.map((group) => (
              <option key={group} value={group}>
                {GROUPS[group]}
              </option>
            ))}
          </Select>
          {opened && !opened.classification_confirmed && (
            <Check
              label="Nhóm này đúng. Chưa xác nhận thì món không được tính"
              checked={form.confirmed ?? false}
              onChange={(event) => change({ confirmed: event.target.checked })}
            />
          )}
        </div>
        {renamed && (
          <p className="rounded-xl border-[1.5px] border-gold px-4 py-3 text-sm">
            Đổi tên hoặc nhóm thì phải hỏi lại nhà hàng về dị ứng. Chất đã biết là có trong món vẫn
            được giữ.
          </p>
        )}
        <div className="grid items-start gap-5 sm:grid-cols-2">
          <Field
            label="Giá nguyên liệu (đồng/kg)"
            inputMode="numeric"
            hint={dish?.price ? sourceText(dish) : "Chưa biết thì để trống."}
            {...input("price")}
          />
          <Field
            label="Một phần nặng (gram)"
            inputMode="decimal"
            hint="Khi mua, gồm cả vỏ và xương."
            {...input("portion")}
          />
        </div>
        {restaurant.tiers.length > 0 && (
          <fieldset>
            <legend className="font-semibold">Có trong vé</legend>
            {restaurant.tiers.map((tier) => (
              <Check
                key={tier.id}
                label={tier.name}
                checked={form.tiers.includes(tier.id)}
                onChange={(event) =>
                  change({
                    tiers: event.target.checked
                      ? [...form.tiers, tier.id]
                      : form.tiers.filter((id) => id !== tier.id),
                  })
                }
              />
            ))}
          </fieldset>
        )}
        <div>
          <Fold title="Chi tiết để tính sát hơn">
            <div className="grid items-start gap-5 sm:grid-cols-2">
              <Field
                label="Phần ăn được (%)"
                inputMode="decimal"
                hint="Để trống nếu ăn được hết."
                {...input("edible")}
              />
              <Field
                label="Tối đa mấy phần một khách"
                inputMode="numeric"
                hint="Để trống nếu không giới hạn."
                {...input("max")}
              />
              <Field
                label="Giá loại chế biến sẵn (đồng/kg)"
                inputMode="numeric"
                hint="Dùng khi nhà hàng phục vụ hàng hấp sẵn."
                {...input("precooked")}
              />
            </div>
          </Fold>
          {dish && (
            <Fold title="Nhà hàng nói gì về dị ứng">
              <p className="mb-4 text-sm text-soft">
                Chỉ ghi điều nhà hàng trả lời. “Không dùng” vẫn có thể nhiễm chéo khi chế biến.
              </p>
              <div className="grid gap-4 sm:grid-cols-2">
                {ALLERGEN_ORDER.map((group) => {
                  const kept = dish.allergens[group];
                  // What saving will leave: a renamed dish keeps only what it is known to contain.
                  const known = renamed && kept !== "contains" ? undefined : kept;
                  return (
                    <Select
                      key={group}
                      label={ALLERGENS[group]}
                      value={known === "contains" ? known : (answers[group] ?? known ?? "")}
                      disabled={known === "contains"}
                      onChange={(event) =>
                        setAnswers({ ...answers, [group]: event.target.value as AllergenAnswer })
                      }
                    >
                      <option value="" disabled>
                        Chưa hỏi
                      </option>
                      {(Object.keys(ANSWERS) as AllergenAnswer[]).map((answer) => (
                        <option key={answer} value={answer}>
                          {ANSWERS[answer]}
                        </option>
                      ))}
                    </Select>
                  );
                })}
              </div>
            </Fold>
          )}
        </div>
        {failure && (
          <p role="alert" className="text-below">
            {failure}
          </p>
        )}
        <Button type="submit" disabled={saving} className="justify-self-start">
          Lưu món
        </Button>
      </form>
    </Dialog>
  );
}

function sourceText(dish: Dish): string {
  const from = dish.price;
  if (!from) return "";
  if (from.provenance === "user") return "Giá do bạn nhập.";
  if (from.provenance === "assumption") return "Giá giả định.";
  const when = from.observed_on ? `, xem ngày ${day(from.observed_on)}` : "";
  return `Nguồn: ${from.source_label ?? "không rõ"}${when}. Tin cậy ${CONFIDENCE[from.confidence]}.`;
}
