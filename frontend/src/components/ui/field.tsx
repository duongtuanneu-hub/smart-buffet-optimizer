import { type ComponentProps, useId } from "react";

interface Shared {
  label: string;
  hint?: string;
  problem?: string | undefined;
}

export function Field({ label, hint, problem, ...input }: Shared & ComponentProps<"input">) {
  const id = useId();
  const about = problem ?? hint;
  return (
    <div>
      <label htmlFor={id} className="mb-1.5 block font-semibold">
        {label}
      </label>
      <input
        id={id}
        className="field"
        aria-invalid={problem ? true : undefined}
        aria-describedby={about ? `${id}-about` : undefined}
        {...input}
      />
      {about && (
        <p id={`${id}-about`} className={`mt-1 text-sm ${problem ? "text-below" : "text-soft"}`}>
          {about}
        </p>
      )}
    </div>
  );
}

export function Select({
  label,
  problem,
  children,
  ...select
}: Omit<Shared, "hint"> & ComponentProps<"select">) {
  const id = useId();
  return (
    <div>
      <label htmlFor={id} className="mb-1.5 block font-semibold">
        {label}
      </label>
      <select
        id={id}
        className="field"
        aria-invalid={problem ? true : undefined}
        aria-describedby={problem ? `${id}-about` : undefined}
        {...select}
      >
        {children}
      </select>
      {problem && (
        <p id={`${id}-about`} className="mt-1 text-sm text-below">
          {problem}
        </p>
      )}
    </div>
  );
}

export function Check({ label, ...input }: { label: string } & ComponentProps<"input">) {
  return (
    <label className="flex min-h-11 items-center gap-3 py-1 leading-snug">
      <input type="checkbox" className="check" {...input} />
      {label}
    </label>
  );
}
