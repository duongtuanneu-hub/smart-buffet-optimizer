import { useState } from "react";
import type { TicketProps } from "@/app";
import type { Allergen } from "@/api/client";
import { SampleNote } from "@/components/feedback";
import { Stars } from "@/components/stars";
import { Button } from "@/components/ui/button";
import { Choice } from "@/components/ui/choice";
import { Check, Field } from "@/components/ui/field";
import { Fold } from "@/components/ui/fold";
import { Slider } from "@/components/ui/slider";
import { fold, grams, price } from "@/lib/format";
import { ALLERGEN_ORDER, ALLERGENS, STYLE_ORDER, STYLES } from "@/lib/labels";
import { to } from "@/lib/router";
import { CAPACITY, useSession } from "@/lib/session";

const AMOUNTS = [
  { value: "300", name: "Ăn ít", hint: "300 g" },
  { value: "450", name: "Vừa phải", hint: "450 g" },
  { value: "600", name: "Ăn khỏe", hint: "600 g" },
];

/** `again`: a result was opened directly, by a reload or a bookmark, and nobody said who is eating. */
export function Profile({ restaurant, tier, again }: TicketProps & { again?: boolean }) {
  const { diner, change, at, changeAt, forget, confirm } = useSession();
  const place = at(restaurant.id);
  const [search, setSearch] = useState("");
  const dishes = restaurant.dishes.filter((dish) => tier.dish_ids.includes(dish.id));
  const found = dishes.filter((dish) => fold(dish.name).includes(fold(search.trim())));
  const toggle = <T,>(list: T[], item: T, on: boolean) =>
    on ? [...list, item] : list.filter((other) => other !== item);

  return (
    <div className="edge pt-4 pb-16">
      <a href={to.restaurant(restaurant.id)} className="link">
        {restaurant.name}
      </a>
      <h1 className="mt-2">Bạn ăn thế nào?</h1>
      <p className="mt-3 text-soft">
        Cho vé {tier.name}, {price(tier.payable_price)}. Chỉ dùng để tính, không lưu lại: đóng trang
        là mất.
      </p>
      {again && (
        <p className="mt-4 max-w-2xl rounded-xl border-[1.5px] border-gold px-4 py-3">
          Hồ sơ không được lưu, nên hãy khai lại trước khi xem kết quả, nhất là dị ứng.
        </p>
      )}
      {restaurant.is_sample && (
        <div className="mt-2 max-w-2xl">
          <SampleNote />
        </div>
      )}

      <form
        className="mt-10 grid max-w-3xl gap-12"
        onSubmit={(event) => {
          event.preventDefault();
          confirm();
          window.location.hash = to.ticket(restaurant.id, tier.id, "result");
        }}
      >
        <section aria-label="Sức ăn">
          <Slider
            label="Sức ăn"
            value={diner.capacity}
            text={grams(diner.capacity)}
            {...CAPACITY}
            onChange={(capacity) => change({ capacity })}
          />
          <Choice
            className="mt-3"
            label="Chọn nhanh sức ăn"
            hideLabel
            options={AMOUNTS}
            value={String(diner.capacity)}
            onChange={(value) => change({ capacity: Number(value) })}
          />
          <p className="mt-2 text-sm text-soft">
            Tính phần ăn được, không tính vỏ và xương. Các mức gợi ý là giả định.
          </p>
        </section>

        <fieldset>
          <legend className="font-show text-2xl">Bạn dị ứng với gì?</legend>
          <p className="mt-1 mb-2 text-sm text-soft">
            Món có chất này, hoặc chưa hỏi rõ nhà hàng, sẽ bị loại khỏi gợi ý.
          </p>
          <div className="grid gap-x-6 sm:grid-cols-2">
            {ALLERGEN_ORDER.slice(0, 7).map(allergen)}
          </div>
          <Fold title="Các chất khác">
            <div className="grid gap-x-6 sm:grid-cols-2">{ALLERGEN_ORDER.slice(7).map(allergen)}</div>
          </Fold>
        </fieldset>

        <Choice
          label="Phong cách ăn"
          options={STYLE_ORDER.map((style) => ({ value: style, ...STYLES[style] }))}
          value={diner.style}
          onChange={(style) => change({ style })}
        />

        <section aria-labelledby="tastes">
          <Fold title="Món không ăn và món thích">
            <h2 id="tastes" className="sr-only">
              Món không ăn và món thích
            </h2>
            <p className="mb-3 text-sm text-soft">
              Số sao chỉ có tác dụng với phong cách “{STYLES.personalized.name}”. Không cho sao thì
              tính là 3.
            </p>
            {Object.keys(place.stars).length > 0 && diner.style !== "personalized" && (
              <Button look="line" className="mb-4" onClick={() => change({ style: "personalized" })}>
                Tính theo số sao của tôi
              </Button>
            )}
            {dishes.length > 8 && (
              <Field
                label="Tìm món"
                type="search"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
              />
            )}
            <ul className="mt-2">
              {found.map((dish) => {
                const avoided = place.avoided.includes(dish.id);
                return (
                  <li
                    key={dish.id}
                    className="flex flex-wrap items-center justify-between gap-x-6 border-b border-line py-2"
                  >
                    <span className={avoided ? "text-soft line-through" : ""}>{dish.name}</span>
                    <span className="flex items-center gap-5">
                      {!avoided && (
                        <Stars
                          dish={dish.name}
                          value={place.stars[dish.id] ?? 3}
                          onChange={(stars) =>
                            changeAt(restaurant.id, { stars: { ...place.stars, [dish.id]: stars } })
                          }
                        />
                      )}
                      <Check
                        label="Không ăn"
                        aria-label={`Không ăn ${dish.name}`}
                        checked={avoided}
                        onChange={(event) =>
                          changeAt(restaurant.id, {
                            avoided: toggle(place.avoided, dish.id, event.target.checked),
                          })
                        }
                      />
                    </span>
                  </li>
                );
              })}
            </ul>
          </Fold>
        </section>

        <div className="flex flex-wrap items-center gap-3">
          <Button type="submit">Xem kết quả</Button>
          <Button look="quiet" onClick={forget}>
            Xóa hết lựa chọn
          </Button>
        </div>
      </form>
    </div>
  );

  function allergen(group: Allergen) {
    return (
      <Check
        key={group}
        label={ALLERGENS[group]}
        checked={diner.allergens.includes(group)}
        onChange={(event) =>
          change({ allergens: toggle(diner.allergens, group, event.target.checked) })
        }
      />
    );
  }
}
