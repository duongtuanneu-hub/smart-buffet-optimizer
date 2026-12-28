import { useRef, useState } from "react";
import {
  api,
  type Allergen,
  type AllergenAnswer,
  type Dish,
  type Question,
  type Restaurant,
} from "@/api/client";
import { ALLERGENS, ANSWERS, explain } from "@/lib/labels";
import { Button } from "./ui/button";
import { Choice } from "./ui/choice";
import { Dialog } from "./ui/dialog";

const OPTIONS = (Object.keys(ANSWERS) as AllergenAnswer[]).map((value) => ({
  value,
  name: ANSWERS[value],
}));

/** One answer per dish and allergen: "no shellfish in the rice" says nothing about the noodles. */
export function AnswerDialog({
  restaurant,
  question,
  allergens,
  onClose,
  onSaved,
}: {
  restaurant: Restaurant;
  question: Question;
  allergens: Allergen[];
  onClose: () => void;
  onSaved: () => void;
}) {
  const [answers, setAnswers] = useState<Record<string, AllergenAnswer>>({});
  const [failure, setFailure] = useState<string>();
  const [saving, setSaving] = useState(false);
  const kept = useRef(false);
  const open: { key: string; dish: Dish; group: Allergen }[] = restaurant.dishes
    .filter((dish) => question.dish_ids.includes(dish.id))
    .flatMap((dish) =>
      allergens
        .filter((group) => !dish.allergens[group])
        .map((group) => ({ key: `${dish.id} ${group}`, dish, group })),
    );

  async function save() {
    setSaving(true);
    setFailure(undefined);
    try {
      for (const { key, dish, group } of open) {
        const answer = answers[key];
        if (!answer) continue;
        await api.recordAllergen(restaurant.id, dish, group, answer);
        kept.current = true;
      }
      onSaved();
    } catch (error) {
      setFailure(explain(error) + (kept.current ? " Các câu trước đó đã lưu." : ""));
      setSaving(false);
    }
  }

  return (
    <Dialog
      title="Nhà hàng trả lời thế nào?"
      description="Câu trả lời được lưu vào thực đơn của nhà hàng, không ghi ai đã hỏi."
      onClose={() => (kept.current ? onSaved() : onClose())}
      busy={saving}
    >
      <div className="grid gap-6">
        {open.map(({ key, dish, group }) => (
          <Choice
            key={key}
            label={`${dish.name}: ${ALLERGENS[group]}`}
            options={OPTIONS}
            value={answers[key] ?? null}
            onChange={(answer) => setAnswers({ ...answers, [key]: answer })}
          />
        ))}
      </div>
      <p className="mt-5 text-sm text-soft">
        “Không dùng” vẫn có thể nhiễm chéo khi chế biến. Người dị ứng nặng cần hỏi trực tiếp nhà
        hàng.
      </p>
      {failure && (
        <p role="alert" className="mt-4 text-below">
          {failure}
        </p>
      )}
      <Button
        className="mt-5"
        disabled={saving || Object.keys(answers).length === 0}
        onClick={() => void save()}
      >
        Lưu câu trả lời
      </Button>
    </Dialog>
  );
}
