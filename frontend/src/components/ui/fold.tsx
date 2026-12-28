import { ChevronDown } from "lucide-react";
import type { ReactNode } from "react";

/** Detail for those who want it. The browser's own element: works with find-in-page. */
export function Fold({ title, children }: { title: string; children: ReactNode }) {
  return (
    <details className="group border-t border-line last:border-b">
      <summary className="flex min-h-15 items-center justify-between gap-4 text-[1.0625rem] font-semibold">
        {title}
        <ChevronDown
          aria-hidden="true"
          className="size-5 flex-none text-gold-ink transition-transform duration-200 group-open:rotate-180"
        />
      </summary>
      <div className="max-w-3xl pb-7">{children}</div>
    </details>
  );
}
