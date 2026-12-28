import { cva, type VariantProps } from "class-variance-authority";
import { Slot } from "radix-ui";
import type { ComponentProps } from "react";
import { cn } from "@/lib/cn";

const styles = cva(
  "inline-flex min-h-12 items-center justify-center gap-2 rounded-full px-6 py-2.5 text-center font-semibold leading-tight transition-transform duration-200 ease-settle active:translate-y-px disabled:opacity-55",
  {
    variants: {
      look: {
        solid: "border-[1.5px] border-act bg-act text-on-act",
        line: "border-[1.5px] border-control text-ink hover:border-act",
        quiet: "min-h-11 px-3 text-gold-ink underline decoration-1 underline-offset-[.28em]",
        danger: "border-[1.5px] border-below text-below",
      },
    },
    defaultVariants: { look: "solid" },
  },
);

type Props = ComponentProps<"button"> & VariantProps<typeof styles> & { asChild?: boolean };

export function Button({ className, look, asChild = false, type = "button", ...props }: Props) {
  if (asChild) return <Slot.Root className={cn(styles({ look }), className)} {...props} />;
  return <button type={type} className={cn(styles({ look }), className)} {...props} />;
}
