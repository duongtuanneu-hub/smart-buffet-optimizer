import { Star } from "lucide-react";
import { useId } from "react";

/** Native radio buttons: arrow keys work, and one tap sets the number. */
export function Stars({ dish, value, onChange }: { dish: string; value: number; onChange: (stars: number) => void }) {
  const name = useId();
  return (
    <fieldset className="flex">
      <legend className="sr-only">Mức yêu thích {dish}</legend>
      {[1, 2, 3, 4, 5].map((stars) => (
        <label
          key={stars}
          className="relative grid h-11 w-9 cursor-pointer place-items-center rounded has-focus-visible:outline-3 has-focus-visible:outline-focus"
        >
          <input
            type="radio"
            name={name}
            className="absolute inset-0 cursor-pointer opacity-0"
            checked={value === stars}
            onChange={() => onChange(stars)}
            aria-label={`${stars} sao`}
          />
          <Star
            aria-hidden="true"
            className={stars <= value ? "size-6 fill-gold text-gold" : "size-6 text-control"}
          />
        </label>
      ))}
    </fieldset>
  );
}
