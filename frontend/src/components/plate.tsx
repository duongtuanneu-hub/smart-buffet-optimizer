import { useState } from "react";
import { cn } from "@/lib/cn";
import { photoOf } from "@/lib/food-images";

/** Decoration next to the dish's name, never a source of facts about it. */
export function Plate({ dish, className, sizes = "120px" }: { dish: string; className?: string; sizes?: string }) {
  const [broken, setBroken] = useState(false);
  const photo = photoOf(dish);
  return (
    <span className={cn("plate", className)} aria-hidden="true">
      {photo && !broken ? (
        <img
          src={photo.small}
          srcSet={`${photo.small} 240w, ${photo.large} 720w`}
          sizes={sizes}
          alt=""
          decoding="async"
          onError={() => setBroken(true)}
        />
      ) : (
        <i />
      )}
    </span>
  );
}
