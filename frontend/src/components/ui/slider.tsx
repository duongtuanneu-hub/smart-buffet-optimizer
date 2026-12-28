import { Slider as Radix } from "radix-ui";

interface Props {
  label: string;
  value: number;
  text: string;
  min: number;
  max: number;
  step: number;
  onChange: (value: number) => void;
  /** Where on the track something happens, for example the break-even point. */
  mark?: { at: number; text: string } | undefined;
}

export function Slider({ label, value, text, min, max, step, onChange, mark }: Props) {
  const place = mark ? ((mark.at - min) / (max - min)) * 100 : 0;
  return (
    <div>
      <div className="flex items-baseline justify-between gap-4">
        <span className="font-semibold">{label}</span>
        <output className="font-show text-[2rem] leading-none whitespace-nowrap">{text}</output>
      </div>
      <Radix.Root
        className="relative mt-2 flex h-11 touch-pan-y items-center select-none"
        value={[value]}
        min={min}
        max={max}
        step={step}
        onValueChange={([next]) => next !== undefined && onChange(next)}
      >
        <Radix.Track className="relative h-1.5 grow rounded-full bg-control">
          <Radix.Range className="absolute h-full rounded-full bg-act" />
        </Radix.Track>
        <Radix.Thumb
          aria-label={label}
          aria-valuetext={text}
          className="block size-8 rounded-full border-[3px] border-raise bg-act shadow-[0_0_0_1.5px_var(--act),0_4px_10px_var(--shade)]"
        />
      </Radix.Root>
      {mark && place >= 0 && place <= 100 && (
        <p
          className="relative -mt-2 h-7 text-sm font-semibold text-gold-ink"
          aria-hidden="true"
        >
          <span
            className="absolute top-0 border-gold pt-1.5 whitespace-nowrap"
            style={
              place > 55
                ? { right: `${100 - place}%`, borderRightWidth: 2, paddingRight: 8 }
                : { left: `${place}%`, borderLeftWidth: 2, paddingLeft: 8 }
            }
          >
            {mark.text}
          </span>
        </p>
      )}
    </div>
  );
}
