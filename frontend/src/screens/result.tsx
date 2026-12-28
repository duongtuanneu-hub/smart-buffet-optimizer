import { useEffect, useRef, useState } from "react";
import type { TicketProps } from "@/app";
import { type Advice, api, type Evaluation } from "@/api/client";
import { Balance } from "@/components/balance";
import { Notes, Problem, Waiting } from "@/components/feedback";
import { Plate } from "@/components/plate";
import { Questions } from "@/components/questions";
import { Button } from "@/components/ui/button";
import { Choice } from "@/components/ui/choice";
import { Fold } from "@/components/ui/fold";
import { Slider } from "@/components/ui/slider";
import { Margin, Reason } from "@/components/verdict";
import { day, estimate, grams, percent, signed } from "@/lib/format";
import { ALLERGENS, CONFIDENCE, HEADLINES, STYLE_ORDER, STYLES } from "@/lib/labels";
import { to } from "@/lib/router";
import { CAPACITY, safetyScope, ticketOf, useSession } from "@/lib/session";
import { useRequest } from "@/lib/use-request";

export function Result({ restaurant, tier, reload, settled }: TicketProps) {
  const { diner, change, at, changeAt } = useSession();
  const place = at(restaurant.id);
  const body = {
    ...ticketOf(restaurant, tier.id, diner, place),
    answered: place.answered,
  };
  const scope = safetyScope(restaurant, body);
  const request = useRequest(
    settled ? JSON.stringify([scope, body]) : null,
    scope,
    (signal) => api.advice(body, signal),
    120,
  );
  const advice = request.data;
  const evaluation = advice?.evaluation;
  // Recording an answer replaces the question that had the focus: go on at the next one.
  const [said, setSaid] = useState("");
  const answered = useRef<string>(undefined);
  useEffect(() => {
    if (!advice || !answered.current) return;
    setSaid(answered.current);
    answered.current = undefined;
    (document.getElementById("ask") ?? document.getElementById("noi-dung"))?.focus();
  }, [advice]);
  // Whoever has moved on, after an error or by changing something else, keeps their place.
  const { error } = request;
  useEffect(() => {
    if (error) answered.current = undefined;
  }, [error]);
  const adjust = (part: Parameters<typeof change>[0]) => {
    answered.current = undefined;
    change(part);
  };
  const stable = evaluation?.provisional ? null : evaluation?.break_even_g.base;

  return (
    <>
      <p role="status" className="sr-only">
        {said}
      </p>
      <div className="edge pt-4 pb-12">
        <div className="flex flex-wrap items-center justify-between gap-x-6">
          <p className="text-soft">
            {restaurant.name}, vé {tier.name}
          </p>
          <a href={to.ticket(restaurant.id, tier.id, "profile")} className="link">
            Sửa hồ sơ
          </a>
        </div>
        <Choice
          className="mt-3 max-w-2xl"
          label="Phong cách ăn"
          hideLabel
          options={STYLE_ORDER.map((style) => ({ value: style, name: STYLES[style].name }))}
          value={diner.style}
          onChange={(style) => adjust({ style })}
        />
        {request.error ? (
          <div className="mt-8">
            <Problem error={request.error} onRetry={request.retry} />
          </div>
        ) : null}
        {!evaluation && !request.error && <Waiting what="Đang tính…" />}
        {evaluation && (
          <div
            className="mt-7 grid gap-x-16 gap-y-8 transition-opacity lg:grid-cols-2"
            aria-busy={request.updating}
            style={{ opacity: request.updating ? 0.6 : 1 }}
          >
            <div>
              <h1>
                <span role="status">{HEADLINES[evaluation.verdict]}</span>
              </h1>
              <div className="mt-4 max-w-lg text-lg">
                <Reason evaluation={evaluation} />
              </div>
              {diner.allergens.length > 0 ? (
                <p className="mt-3 text-sm font-semibold">
                  Đã loại món có hoặc chưa rõ về:{" "}
                  {diner.allergens.map((group) => ALLERGENS[group]).join(", ")}.
                </p>
              ) : (
                <p className="mt-3 text-sm text-soft">Bạn chưa khai dị ứng nào.</p>
              )}
              <div className="mt-6">
                <Margin evaluation={evaluation} />
              </div>
            </div>
            <Balance evaluation={evaluation} />
          </div>
        )}
        <div className="mt-10 max-w-2xl">
          <Slider
            label="Sức ăn của bạn"
            value={diner.capacity}
            text={grams(diner.capacity)}
            {...CAPACITY}
            onChange={(capacity) => adjust({ capacity })}
            mark={stable ? { at: stable, text: `hòa vốn từ ${grams(stable)}` } : undefined}
          />
          {evaluation && !evaluation.provisional && evaluation.reference_value && (
            <p className="text-sm text-soft">
              {stable
                ? `Ăn từ ${grams(stable)} trở lên thì giá trị luôn đạt giá vé.`
                : "Trong mức ăn được xét, chưa có mức nào mà từ đó trở lên luôn đạt giá vé."}
            </p>
          )}
        </div>
      </div>

      {advice && evaluation && (
        <>
          <MenuBand evaluation={evaluation} allergic={diner.allergens.length > 0} />
          <div className="edge grid gap-14 py-14">
            <Questions
              restaurant={restaurant}
              questions={advice.questions}
              allergens={diner.allergens}
              place={place}
              onPlace={(part) => changeAt(restaurant.id, part)}
              onAnswered={(message, changedMenu) => {
                answered.current = message;
                setSaid("");
                if (changedMenu) reload();
              }}
            />
            <MaxValue advice={advice} onChoose={() => adjust({ style: "max_value" })} />
            <section aria-labelledby="next">
              <h2 id="next">Muốn chắc hơn?</h2>
              <div className="mt-4 flex flex-wrap gap-3">
                <Button asChild>
                  <a href={to.ticket(restaurant.id, tier.id, "what-if")}>Thử đổi sức ăn, giá vé</a>
                </Button>
                {restaurant.tiers.length > 1 && (
                  <Button asChild look="line">
                    <a href={to.ticket(restaurant.id, tier.id, "compare")}>So với vé khác</a>
                  </Button>
                )}
              </div>
            </section>
            <Deep advice={advice} />
            <Notes evaluations={[evaluation]} sample={restaurant.is_sample} />
          </div>
        </>
      )}
    </>
  );
}

function MenuBand({ evaluation, allergic }: { evaluation: Evaluation; allergic: boolean }) {
  if (evaluation.menu.length === 0) return null;
  const total = evaluation.menu.reduce((sum, item) => sum + item.edible_g, 0);
  return (
    <section className="table-band bg-page py-14 text-ink" aria-labelledby="menu">
      <div className="edge">
        <h2 id="menu">
          {evaluation.provisional ? "Món đã đủ thông tin" : "Nên ăn gì với vé này"}
        </h2>
        <p className="mt-2 max-w-2xl text-soft">
          {evaluation.provisional
            ? "Mới tính trên các món đủ thông tin, chưa phải kết quả cuối."
            : `${grams(total)} ăn được, theo phong cách ${STYLES[evaluation.style].name}.`}
        </p>
        {allergic && (
          <p className="mt-2 max-w-2xl">
            Vẫn cần hỏi lại nhà hàng về thành phần và nhiễm chéo của từng món trước khi ăn.
          </p>
        )}
        <ul className="mt-7 grid gap-x-8 gap-y-5 sm:grid-cols-3 sm:gap-y-10 lg:grid-cols-4">
          {evaluation.menu.map((item) => (
            <li
              key={item.dish_id}
              className="grid grid-cols-[88px_1fr] items-center gap-4 sm:block sm:text-center"
            >
              <Plate dish={item.dish_name} className="sm:mx-auto sm:max-w-44" sizes="(min-width: 640px) 176px, 88px" />
              <div className="sm:mt-4">
                <h3>{item.dish_name}</h3>
                <p className="text-sm text-soft">
                  {item.portions} phần, {grams(item.edible_g)}
                </p>
                {!evaluation.provisional && (
                  <p className="font-semibold">{estimate(item.reference_value)}</p>
                )}
              </div>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}

/** The same ticket eaten for money only, so the diner sees what their style costs (D-49). */
function MaxValue({ advice, onChoose }: { advice: Advice; onChoose: () => void }) {
  const max = advice.other_styles.find((other) => other.style === "max_value");
  if (!max) return null;
  return (
    <section aria-labelledby="max" className="max-w-2xl">
      <h2 id="max">Nếu chỉ ăn món đắt tiền</h2>
      <p className="mt-3 text-lg">
        {max.margin === null || !max.reference_value ? (
          <>{HEADLINES[max.verdict]}.</>
        ) : (
          <>
            {HEADLINES[max.verdict]}: giá trị khoảng <b>{estimate(max.reference_value.base)}</b>,{" "}
            {signed(max.margin)} so với giá vé.
          </>
        )}
      </p>
      <Button look="quiet" className="mt-1 px-0" onClick={onChoose}>
        Xem theo cách này
      </Button>
    </section>
  );
}

function Deep({ advice }: { advice: Advice }) {
  const { evaluation, not_chosen } = advice;
  const change = evaluation.sensitivity;
  const first = evaluation.first_break_even_g.base;
  const lines: string[] = [];
  if (!evaluation.provisional && first !== null)
    lines.push(`Giá trị chạm giá vé lần đầu ở ${grams(first)}.`);
  const after = { down: change?.verdict_after_down, up: change?.verdict_after_up };
  if (change && after.down)
    lines.push(
      change.down_percent === null
        ? "Nếu mọi giá nguyên liệu giảm, có thể sớm không đủ dữ liệu để kết luận."
        : `Mọi giá nguyên liệu giảm ${percent(change.down_percent)} thì kết luận thành “${HEADLINES[after.down]}”.`,
    );
  if (change && after.up)
    lines.push(
      change.up_percent === null
        ? "Nếu mọi giá nguyên liệu tăng, có thể sớm không đủ dữ liệu để kết luận."
        : `Mọi giá nguyên liệu tăng ${percent(change.up_percent)} thì kết luận thành “${HEADLINES[after.up]}”.`,
    );
  return (
    <section aria-labelledby="deep">
      <h2 id="deep" className="mb-4">
        Phân tích sâu
      </h2>
      {lines.length > 0 && (
        <Fold title="Điều gì làm đổi kết luận">
          <ul className="grid gap-2">
            {lines.map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>
        </Fold>
      )}
      {evaluation.menu.length > 0 && (
        <Fold title="Giá lấy từ đâu">
          <ul className="grid gap-3">
            {evaluation.menu.map(({ dish_id, dish_name, price_source: source }) => (
              <li key={dish_id}>
                <b>{dish_name}</b>:{" "}
                {source.provenance === "sourced" ? (
                  <>
                    {source.url ? (
                      <a
                        className="text-gold-ink underline"
                        href={source.url}
                        target="_blank"
                        rel="noreferrer noopener"
                      >
                        {source.label}
                      </a>
                    ) : (
                      source.label
                    )}
                    {source.observed_on && `, xem ngày ${day(source.observed_on)}`}, tin cậy{" "}
                    {CONFIDENCE[source.confidence]}
                  </>
                ) : source.provenance === "user" ? (
                  "giá do bạn nhập"
                ) : (
                  "giá giả định"
                )}
              </li>
            ))}
          </ul>
        </Fold>
      )}
      {not_chosen.length > 0 && (
        <Fold title={`Vì sao không chọn ${not_chosen.length} món khác`}>
          <ul className="grid gap-2">
            {not_chosen.map((dish) => (
              <li key={dish.dish_id}>
                <b>{dish.dish_name}</b>:{" "}
                {dish.value_change_if_included === null
                  ? "một phần không vừa sức ăn hoặc giới hạn của phong cách này"
                  : Math.abs(dish.value_change_if_included) < 500
                    ? "thêm vào thì giá trị gần như không đổi"
                    : `nếu bắt buộc có, giá trị ${signed(dish.value_change_if_included)}`}
              </li>
            ))}
          </ul>
        </Fold>
      )}
      {evaluation.not_usable.length > 0 && (
        <Fold title={`${evaluation.not_usable.length} món không dùng để tính`}>
          <ul className="grid gap-2">
            {evaluation.not_usable.map((dish) => (
              <li key={dish.dish_id}>
                <b>{dish.dish_name}</b>: {dish.message}
              </li>
            ))}
          </ul>
        </Fold>
      )}
    </section>
  );
}
