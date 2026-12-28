import { useState } from "react";
import type { RestaurantProps } from "@/app";
import { api, ApiError } from "@/api/client";
import { SampleNote } from "@/components/feedback";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Field } from "@/components/ui/field";
import { parseNumber, parsePrice, price } from "@/lib/format";
import { explain } from "@/lib/labels";
import { to } from "@/lib/router";

export function RestaurantScreen({ restaurant, reload }: RestaurantProps) {
  const [adding, setAdding] = useState(false);
  const { tiers, dishes } = restaurant;
  return (
    <div className="edge pt-4 pb-16">
      <a href={to.restaurants} className="link">
        Mọi nhà hàng
      </a>
      <h1 className="mt-2">{restaurant.name}</h1>
      {restaurant.is_sample && (
        <div className="mt-3 max-w-2xl">
          <SampleNote />
        </div>
      )}

      <section className="mt-10" aria-labelledby="tickets">
        <h2 id="tickets">Bạn định mua vé nào?</h2>
        {tiers.length === 0 && (
          <p className="mt-2 text-soft">Chưa có hạng vé. Thêm giá vé để bắt đầu.</p>
        )}
        <ul className="mt-4 border-t border-line">
          {tiers.map((tier) => (
            <li
              key={tier.id}
              className="flex flex-wrap items-center justify-between gap-x-8 gap-y-3 border-b border-line py-5"
            >
              <div>
                <h3 className="text-2xl">{tier.name}</h3>
                <p>
                  <b>{price(tier.payable_price)}</b> phải trả
                  {tier.payable_price !== tier.list_price && (
                    <span className="text-soft">
                      {" "}
                      (niêm yết {price(tier.list_price)}, thêm thuế và phụ thu)
                    </span>
                  )}
                </p>
                <p className="text-sm text-soft">{tier.dish_ids.length} món</p>
              </div>
              {tier.dish_ids.length > 0 ? (
                <Button asChild>
                  <a href={to.ticket(restaurant.id, tier.id, "profile")}>
                    Kiểm tra vé<span className="sr-only"> {tier.name}</span>
                  </a>
                </Button>
              ) : (
                <Button asChild look="line">
                  <a href={to.menu(restaurant.id)}>
                    Thêm món<span className="sr-only"> cho vé {tier.name}</span>
                  </a>
                </Button>
              )}
            </li>
          ))}
        </ul>
        <div className="mt-5 flex flex-wrap gap-3">
          <Button look={tiers.length ? "line" : "solid"} onClick={() => setAdding(true)}>
            Thêm hạng vé
          </Button>
          <Button asChild look="line">
            <a href={to.menu(restaurant.id)}>
              {dishes.length ? `Xem và sửa thực đơn (${dishes.length} món)` : "Nhập thực đơn"}
            </a>
          </Button>
        </div>
      </section>
      {adding && (
        <NewTier
          restaurant={restaurant}
          reload={() => {
            setAdding(false);
            reload();
          }}
          onClose={() => setAdding(false)}
        />
      )}
    </div>
  );
}

function NewTier({ restaurant, reload, onClose }: RestaurantProps & { onClose: () => void }) {
  const [form, setForm] = useState({ name: "", list: "", surcharge: "", tax: "" });
  const [problems, setProblems] = useState<Partial<Record<keyof typeof form, string>>>({});
  const [failure, setFailure] = useState<string>();
  const [saving, setSaving] = useState(false);
  const input = (key: keyof typeof form) => ({
    value: form[key],
    problem: problems[key],
    autoComplete: "off",
    onChange: (event: { target: { value: string } }) => {
      setForm({ ...form, [key]: event.target.value });
      setProblems({ ...problems, [key]: undefined });
    },
  });
  const share = (text: string) => (/^0*$/.test(text.trim()) ? 0 : parseNumber(text));

  function save() {
    const list = parsePrice(form.list);
    const surcharge = share(form.surcharge);
    const tax = share(form.tax);
    const wrong = "Nhập phần trăm từ 0 đến 100, hoặc để trống.";
    const found = {
      ...(form.name.trim() ? {} : { name: "Nhập tên vé, ví dụ Buffet tối." }),
      ...(list ? {} : { list: "Nhập giá bằng số, ví dụ 499000." }),
      ...(surcharge !== null && surcharge <= 100 ? {} : { surcharge: wrong }),
      ...(tax !== null && tax <= 100 ? {} : { tax: wrong }),
    };
    setProblems(found);
    if (Object.keys(found).length || !list || surcharge === null || tax === null) return;
    setSaving(true);
    api
      .createTier(restaurant.id, {
        name: form.name,
        list_price: list,
        surcharge_percent: surcharge,
        tax_percent: tax,
        dish_ids: restaurant.dishes.map((dish) => dish.id),
      })
      .then(reload, (error: unknown) => {
        setSaving(false);
        if (error instanceof ApiError && error.code === "conflict") {
          setProblems({ name: "Nhà hàng này đã có vé tên đó." });
        } else setFailure(explain(error));
      });
  }

  return (
    <Dialog title="Thêm hạng vé" onClose={onClose} busy={saving}>
      <form
        noValidate
        className="grid gap-5"
        onSubmit={(event) => {
          event.preventDefault();
          save();
        }}
      >
        <Field label="Tên vé" {...input("name")} maxLength={200} />
        <Field label="Giá niêm yết một người (đồng)" inputMode="numeric" {...input("list")} />
        <div className="grid grid-cols-2 gap-4">
          <Field label="Phụ thu (%)" inputMode="decimal" {...input("surcharge")} />
          <Field label="Thuế (%)" inputMode="decimal" {...input("tax")} />
        </div>
        <p className="text-sm text-soft">
          Để trống phụ thu và thuế nếu giá đã gồm.
          {restaurant.dishes.length > 0 &&
            ` Vé mới có đủ ${restaurant.dishes.length} món hiện có; bỏ bớt món ở màn thực đơn.`}
        </p>
        {failure && (
          <p role="alert" className="text-below">
            {failure}
          </p>
        )}
        <Button type="submit" disabled={saving} className="justify-self-start">
          Lưu hạng vé
        </Button>
      </form>
    </Dialog>
  );
}
