import type { Evaluation, Verdict } from "@/api/client";
import { estimate, price } from "@/lib/format";

/** The tilt follows the verdict, not the amount, so it can never contradict the words. */
const TILT: Record<Verdict, number> = {
  worth_it: 5,
  leaning_worth_it: 3,
  leaning_not_worth_it: -3,
  not_worth_it: -5,
  insufficient_data: 0,
};

/**
 * A pair of scales whose pivot is the ticket price. Left of it the ticket weighs more, right of it
 * the food does. The band is the range of the estimate, drawn to scale.
 */
export function Balance({ evaluation }: { evaluation: Evaluation }) {
  const value = evaluation.reference_value;
  if (!value || evaluation.provisional) return null;
  const ticket = evaluation.payable_price;
  const reach = Math.max(Math.abs(value.low - ticket), Math.abs(value.high - ticket), ticket * 0.3);
  const at = (amount: number) => 50 + ((amount - ticket) / reach) * 48;
  const low = at(value.low);
  const high = at(value.high);
  return (
    <figure>
      <div aria-hidden="true">
        <div className="flex justify-between text-sm text-soft">
          <span>Giá vé nặng hơn</span>
          <span>Món ăn nặng hơn</span>
        </div>
        <div className="relative h-32 overflow-x-clip sm:h-36">
          <div
            className="beam-arm absolute inset-x-2 top-12 h-[3px] rounded-full bg-ink"
            style={{ transform: `rotate(${TILT[evaluation.verdict]}deg)` }}
          >
            <span
              className="absolute -top-[3px] h-[9px] rounded-full bg-gold"
              style={{ left: `${low}%`, width: `${high - low}%` }}
            />
            <span
              className="absolute top-1/2 size-6 -translate-1/2 rounded-full border-4 border-page bg-act"
              style={{ left: `${at(value.base)}%` }}
            />
          </div>
          <svg viewBox="0 0 40 60" className="absolute top-[50px] left-1/2 h-14 -translate-x-1/2 fill-ink">
            <path d="M20 0 31 56H9z" />
            <path d="M0 56h40v3H0z" />
          </svg>
          <p className="absolute inset-x-0 bottom-0 text-center font-semibold">
            Giá vé {price(ticket)}
          </p>
        </div>
      </div>
      <figcaption className="mt-3">
        <dl className="grid grid-cols-3 gap-3 text-center">
          {(
            [
              ["Mức thấp", value.low],
              ["Ước tính", value.base],
              ["Mức cao", value.high],
            ] as const
          ).map(([name, amount]) => (
            <div key={name}>
              <dt className="text-sm text-soft">{name}</dt>
              <dd className="font-semibold whitespace-nowrap tabular-nums">{estimate(amount)}</dd>
            </div>
          ))}
        </dl>
      </figcaption>
    </figure>
  );
}
