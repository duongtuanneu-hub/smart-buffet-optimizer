import { useState } from "react";
import type { TicketProps } from "@/app";
import { api, type Comparison, type Evaluation, type Restaurant, type Tier } from "@/api/client";
import { Empty, Problem, SampleNote, Waiting } from "@/components/feedback";
import { Plate } from "@/components/plate";
import { Button } from "@/components/ui/button";
import { Select } from "@/components/ui/field";
import { Margin, Reason } from "@/components/verdict";
import { estimate, grams, price } from "@/lib/format";
import { HEADLINES, STYLES } from "@/lib/labels";
import { to } from "@/lib/router";
import { safetyScope, ticketOf, useSession } from "@/lib/session";
import { useRequest } from "@/lib/use-request";

export function Compare({ restaurant, tier, settled }: TicketProps) {
  const { diner, at } = useSession();
  const others = restaurant.tiers.filter((t) => t.id !== tier.id);
  const [chosen, setChosen] = useState(others[0]?.id ?? "");
  const other = others.find((t) => t.id === chosen);
  const body = ticketOf(restaurant, tier.id, diner, at(restaurant.id));
  const scope = `${chosen} ${safetyScope(restaurant, body)}`;
  const request = useRequest(
    settled && other ? JSON.stringify([scope, body]) : null,
    scope,
    (signal) => api.compare(body, chosen, signal),
  );
  const result = request.data;
  return (
    <div className="edge pt-4 pb-16">
      <a href={to.ticket(restaurant.id, tier.id, "result")} className="link">
        Kết quả vé {tier.name}
      </a>
      {!other ? (
        <div className="mt-4">
          <Empty title="Nhà hàng này mới có một vé" page>
            <a className="link" href={to.restaurant(restaurant.id)}>
              Thêm hạng vé để so sánh
            </a>
          </Empty>
        </div>
      ) : (
        <>
          <h1 className="mt-2">
            <span role="status">{result ? headline(result, tier, other) : "So sánh hai vé"}</span>
          </h1>
          <p className="mt-3 text-soft">
            Cùng một người: {grams(diner.capacity)}, phong cách {STYLES[diner.style].name}
            {diner.allergens.length > 0 && ", cùng khai báo dị ứng"}.
          </p>
          {others.length > 1 && (
            <div className="mt-5 max-w-sm">
              <Select
                label="So với vé"
                value={chosen}
                onChange={(event) => setChosen(event.target.value)}
              >
                {others.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.name}, {price(t.payable_price)}
                  </option>
                ))}
              </Select>
            </div>
          )}
          {request.error ? (
            <div className="mt-6">
              <Problem error={request.error} onRetry={request.retry} />
            </div>
          ) : null}
          {!result && !request.error && <Waiting what="Đang so sánh…" />}
          {result && (
            <>
              <p className="mt-6 max-w-2xl text-lg">{difference(result, tier, other)}</p>
              <div className="mt-10 grid gap-x-16 gap-y-12 md:grid-cols-2">
                <Column restaurant={restaurant} tier={tier} evaluation={result.first} />
                <Column restaurant={restaurant} tier={other} evaluation={result.second} />
              </div>
              <OnlyIn restaurant={restaurant} one={tier} two={other} />
              {result.reference && (
                <p className="mt-10 max-w-2xl text-soft">
                  Nếu chỉ ăn món đắt tiền: vé {tier.name}{" "}
                  {HEADLINES[result.reference.first.verdict].toLowerCase()}, vé {other.name}{" "}
                  {HEADLINES[result.reference.second.verdict].toLowerCase()}.
                </p>
              )}
              {restaurant.is_sample && (
                <div className="mt-6 max-w-2xl">
                  <SampleNote />
                </div>
              )}
            </>
          )}
        </>
      )}
    </div>
  );
}

function headline(result: Comparison, one: Tier, two: Tier): string {
  switch (result.outcome) {
    case "first":
      return `${one.name} hợp với bạn hơn`;
    case "second":
      return `${two.name} hợp với bạn hơn`;
    case "neither":
      return "Cả hai vé đều không đáng với bạn";
    default:
      return "Chưa đủ dữ liệu để so sánh";
  }
}

/** What the more expensive ticket adds, next to what it costs. Only with two real results. */
function difference(result: Comparison, one: Tier, two: Tier): string {
  const { first, second } = result;
  if (first.provisional || second.provisional || !first.reference_value || !second.reference_value) {
    const lacking = [first.provisional && one.name, second.provisional && two.name].filter(Boolean);
    return lacking.length
      ? `Vé ${lacking.join(" và ")} còn thiếu dữ liệu, nên chưa nói được phần chênh giá có đáng không.`
      : "Có vé không còn món nào dùng được với hồ sơ của bạn.";
  }
  const pricier = first.payable_price >= second.payable_price;
  const [high, low] = pricier ? [first, second] : [second, first];
  const [highName, lowName] = pricier ? [one.name, two.name] : [two.name, one.name];
  const cost = high.payable_price - low.payable_price;
  const gain = (high.reference_value?.base ?? 0) - (low.reference_value?.base ?? 0);
  if (cost === 0) return "Hai vé cùng giá.";
  const adds =
    Math.abs(gain) < 500
      ? "không thêm giá trị nào cho bạn"
      : gain > 0
        ? `thêm cho bạn khoảng ${estimate(gain)} giá trị món ăn`
        : `lại cho bạn ít hơn khoảng ${estimate(-gain)} giá trị món ăn`;
  return `${highName} đắt hơn ${lowName} ${price(cost)} và ${adds}.`;
}

function Column({ restaurant, tier, evaluation }: { restaurant: Restaurant; tier: Tier; evaluation: Evaluation }) {
  return (
    <section aria-label={`Vé ${tier.name}`}>
      <p className="text-soft">
        Vé {tier.name}, {price(evaluation.payable_price)}
      </p>
      <h2 className="mt-1 text-4xl">{HEADLINES[evaluation.verdict]}</h2>
      <div className="mt-3 mb-5">
        <Reason evaluation={evaluation} />
      </div>
      <Margin evaluation={evaluation} />
      {!evaluation.provisional && (
        <ul className="mt-6 grid gap-3">
          {evaluation.menu.slice(0, 4).map((item) => (
            <li key={item.dish_id} className="grid grid-cols-[52px_1fr] items-center gap-3">
              <Plate dish={item.dish_name} sizes="52px" />
              <span>
                {item.portions} phần {item.dish_name}
              </span>
            </li>
          ))}
        </ul>
      )}
      <Button asChild look="line" className="mt-6">
        <a href={to.ticket(restaurant.id, tier.id, "result")}>
          Xem đầy đủ<span className="sr-only"> vé {tier.name}</span>
        </a>
      </Button>
    </section>
  );
}

function OnlyIn({ restaurant, one, two }: { restaurant: Restaurant; one: Tier; two: Tier }) {
  const lines = [
    [one, two],
    [two, one],
  ].flatMap(([a, b]) => {
    if (!a || !b) return [];
    const names = restaurant.dishes
      .filter((dish) => a.dish_ids.includes(dish.id) && !b.dish_ids.includes(dish.id))
      .map((dish) => dish.name);
    return names.length ? [{ tier: a.name, names }] : [];
  });
  if (!lines.length) return null;
  return (
    <section className="mt-12 max-w-3xl border-t border-line pt-6" aria-labelledby="only">
      <h2 id="only">Khác nhau ở món nào</h2>
      {lines.map(({ tier, names }) => (
        <p key={tier} className="mt-3">
          Chỉ có ở vé {tier}: {names.join(", ")}.
        </p>
      ))}
    </section>
  );
}
