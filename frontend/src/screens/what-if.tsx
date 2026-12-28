import { useState } from "react";
import type { TicketProps } from "@/app";
import { api, type Evaluation } from "@/api/client";
import { Balance } from "@/components/balance";
import { Notes, Problem, Waiting } from "@/components/feedback";
import { Button } from "@/components/ui/button";
import { Slider } from "@/components/ui/slider";
import { Margin, Reason } from "@/components/verdict";
import { grams, price } from "@/lib/format";
import { HEADLINES } from "@/lib/labels";
import { to } from "@/lib/router";
import { CAPACITY, safetyScope, ticketOf, useSession } from "@/lib/session";
import { useRequest } from "@/lib/use-request";

export function WhatIfScreen({ restaurant, tier, settled }: TicketProps) {
  const { diner, change, at } = useSession();
  const start = { capacity: diner.capacity, ticket: tier.payable_price };
  const [now, setNow] = useState(start);
  const body = ticketOf(restaurant, tier.id, diner, at(restaurant.id));
  const scope = safetyScope(restaurant, body);
  const changes = { capacity_g: now.capacity, payable_price: now.ticket };
  const request = useRequest(
    settled ? JSON.stringify([scope, body, changes]) : null,
    scope,
    (signal) => api.whatIf(body, changes, signal),
    120,
  );
  const result = request.data;
  const touched = now.capacity !== start.capacity || now.ticket !== start.ticket;
  const step = 5000;
  const range = {
    min: Math.max(step, Math.floor((start.ticket * 0.5) / step) * step),
    max: Math.ceil((start.ticket * 1.5) / step) * step,
  };

  return (
    <div className="edge pt-4 pb-16">
      <a href={to.ticket(restaurant.id, tier.id, "result")} className="link">
        Kết quả vé {tier.name}
      </a>
      <h1 className="mt-2">Nếu khác đi thì sao?</h1>
      <p className="mt-3 text-soft">Chỉ thử trên màn này, không sửa hồ sơ hay giá vé đã lưu.</p>
      <div className="mt-8 grid gap-x-16 gap-y-8 lg:grid-cols-2">
        <Slider
          label="Sức ăn"
          value={now.capacity}
          text={grams(now.capacity)}
          {...CAPACITY}
          onChange={(capacity) => setNow({ ...now, capacity })}
        />
        <Slider
          label="Giá vé phải trả"
          value={now.ticket}
          text={price(now.ticket)}
          {...range}
          step={step}
          onChange={(ticket) => setNow({ ...now, ticket })}
        />
      </div>
      <div className="mt-6 flex min-h-12 flex-wrap gap-3">
        {touched && (
          <Button look="line" onClick={() => setNow(start)}>
            Về như ban đầu
          </Button>
        )}
        {now.capacity !== start.capacity && (
          <Button look="quiet" onClick={() => change({ capacity: now.capacity })}>
            Dùng sức ăn {grams(now.capacity)} cho hồ sơ
          </Button>
        )}
      </div>
      {request.error ? <Problem error={request.error} onRetry={request.retry} /> : null}
      {!result && !request.error && <Waiting what="Đang tính…" />}
      {result && (
        <div
          className="mt-8 grid gap-x-16 gap-y-12 border-t border-line pt-8 lg:grid-cols-2"
          aria-busy={request.updating}
          style={{ opacity: request.updating ? 0.6 : 1 }}
        >
          <Side title="Hiện tại" evaluation={result.before} />
          <Side title="Nếu đổi" evaluation={result.after} live />
        </div>
      )}
      {result && (
        <div className="mt-10">
          <Notes
            evaluations={[result.before, result.after]}
            names={["Hiện tại", "Nếu đổi"]}
            sample={restaurant.is_sample}
          />
        </div>
      )}
    </div>
  );
}

function Side({ title, evaluation, live }: { title: string; evaluation: Evaluation; live?: boolean }) {
  return (
    <section aria-label={title}>
      <p className="text-soft">
        {title}: {grams(evaluation.capacity_g)}, vé {price(evaluation.payable_price)}
      </p>
      <h2 className="mt-1 text-4xl">
        <span role={live ? "status" : undefined}>{HEADLINES[evaluation.verdict]}</span>
      </h2>
      <div className="mt-3 mb-5">
        <Reason evaluation={evaluation} />
      </div>
      <Margin evaluation={evaluation} />
      <div className="mt-6">
        <Balance evaluation={evaluation} />
      </div>
    </section>
  );
}
