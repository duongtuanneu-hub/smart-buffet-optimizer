import type { ReactNode } from "react";
import type { Evaluation } from "@/api/client";
import { explain } from "@/lib/labels";
import { Button } from "./ui/button";

export function Problem({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  return (
    <div role="alert" className="max-w-2xl rounded-xl border-[1.5px] border-below bg-raise px-5 py-4">
      <p>{explain(error)}</p>
      {onRetry && (
        <Button look="line" className="mt-3" onClick={onRetry}>
          Thử lại
        </Button>
      )}
    </div>
  );
}

/** Appears only when an answer is not there yet; nothing is ever slowed down to show it. */
export function Waiting({ what }: { what: string }) {
  return (
    <p role="status" className="py-10 text-soft">
      {what}
    </p>
  );
}

export function SampleNote() {
  return (
    <p className="text-sm text-soft">
      <strong className="text-ink">Dữ liệu mẫu.</strong> Nhà hàng, thực đơn, giá vé và câu trả lời
      về dị ứng đều hư cấu. Đừng dùng để quyết định mua vé thật.
    </p>
  );
}

/** What the API says must stand next to its results, each line once. */
export function Notes({ evaluations, sample }: { evaluations: Evaluation[]; sample: boolean }) {
  const lines = [...new Set(evaluations.flatMap((evaluation) => evaluation.notes))];
  return (
    <section aria-label="Lưu ý" className="max-w-3xl">
      {sample && <SampleNote />}
      <ul className="mt-2 grid gap-1 text-sm text-soft">
        {lines.map((line) => (
          <li key={line}>{line}</li>
        ))}
      </ul>
    </section>
  );
}

/** `page` when it is all the screen has to say, so its title is the title of the page. */
export function Empty({ title, page, children }: { title: string; page?: boolean; children: ReactNode }) {
  return (
    <div className="rounded-2xl border border-line bg-raise px-6 py-8">
      {page ? <h1 className="text-4xl">{title}</h1> : <h2>{title}</h2>}
      <div className="mt-2 max-w-xl text-soft">{children}</div>
    </div>
  );
}
