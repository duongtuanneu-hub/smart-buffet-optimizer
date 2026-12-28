import type { Evaluation } from "@/api/client";
import { estimate, price, signed } from "@/lib/format";

/** What the verdict rests on, in one or two sentences. Never a total next to "not enough data". */
export function Reason({ evaluation }: { evaluation: Evaluation }) {
  const { reference_value: value, margin, payable_price } = evaluation;
  if (evaluation.provisional) {
    return (
      <ul className="grid gap-1">
        {evaluation.gaps.map((gap) => (
          <li key={gap.code}>{gap.message}</li>
        ))}
      </ul>
    );
  }
  if (!value || margin === null) {
    return <p>Với hồ sơ của bạn, không còn món nào của vé này dùng được để tính.</p>;
  }
  return (
    <p>
      Phần bạn ăn được có giá trị khoảng <b>{estimate(value.base)}</b>, còn vé là{" "}
      <b>{price(payable_price)}</b>.
    </p>
  );
}

export function Margin({ evaluation }: { evaluation: Evaluation }) {
  const { margin } = evaluation;
  if (evaluation.provisional || margin === null) return null;
  return (
    <p className={`font-show text-5xl leading-none ${margin < 0 ? "text-below" : "text-act"}`}>
      {signed(margin)}
      <span className="mt-2 block font-read text-sm text-soft">
        {margin < 0 ? "thấp hơn giá vé" : "cao hơn giá vé"}, theo giá nguyên liệu tham chiếu
      </span>
    </p>
  );
}
