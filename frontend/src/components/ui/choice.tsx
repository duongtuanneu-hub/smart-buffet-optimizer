import { RadioGroup } from "radix-ui";
import { cn } from "@/lib/cn";

interface Option<T extends string> {
  value: T;
  name: string;
  hint?: string;
}

interface Props<T extends string> {
  label: string;
  hideLabel?: boolean;
  options: Option<T>[];
  value: T | null;
  onChange: (value: T) => void;
  className?: string;
}

/** One answer out of a few, all visible. */
export function Choice<T extends string>(props: Props<T>) {
  const { label, hideLabel, options, value, onChange, className } = props;
  return (
    <div className={className}>
      <p className={hideLabel ? "sr-only" : "mb-2 font-semibold"}>{label}</p>
      <RadioGroup.Root
        aria-label={label}
        value={value ?? ""}
        onValueChange={(next) => onChange(next as T)}
        className="grid grid-cols-[repeat(auto-fit,minmax(9rem,1fr))] gap-2"
      >
        {options.map((option) => (
          <RadioGroup.Item
            key={option.value}
            value={option.value}
            className={cn(
              "min-h-12 rounded-xl border px-3.5 py-2 text-left leading-snug",
              option.value === value
                ? "border-act bg-raise text-ink shadow-[inset_0_0_0_1px_var(--act)]"
                : "border-control text-soft",
            )}
          >
            <span className={cn("block", option.value === value && "font-semibold")}>
              {option.name}
            </span>
            {option.hint && <span className="block text-sm">{option.hint}</span>}
          </RadioGroup.Item>
        ))}
      </RadioGroup.Root>
    </div>
  );
}
