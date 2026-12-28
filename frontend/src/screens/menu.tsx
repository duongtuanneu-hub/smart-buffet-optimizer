import { useEffect, useMemo, useRef, useState } from "react";
import type { RestaurantProps } from "@/app";
import { api, type Allergen, type Dish, type DishGroup } from "@/api/client";
import { DishForm } from "@/components/dish-form";
import { CsvImport } from "@/components/csv-import";
import { Empty, SampleNote } from "@/components/feedback";
import { Plate } from "@/components/plate";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Field, Select } from "@/components/ui/field";
import { fold, grams, price } from "@/lib/format";
import { ALLERGEN_ORDER, explain, GROUP_ORDER, GROUPS } from "@/lib/labels";
import { to } from "@/lib/router";

type Open = { kind: "add" } | { kind: "csv" } | { kind: "edit" | "delete"; dish: Dish } | null;
type Filter = "all" | "no-price" | "unverified" | DishGroup;

const isValued = (dish: Dish) => dish.price !== null && dish.portion_g !== null;

/** Groups nobody asked the restaurant about, or where it could not answer. */
export const openAllergens = (dish: Dish): Allergen[] =>
  ALLERGEN_ORDER.filter((group) => {
    const status = dish.allergens[group];
    return status === undefined || status === "unanswered";
  });

export function Menu({ restaurant, reload }: RestaurantProps) {
  const [open, setOpen] = useState<Open>(null);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState<Filter>("all");
  const [said, setSaid] = useState("");
  const dishes = restaurant.dishes;
  const found = useMemo(
    () =>
      dishes.filter((dish) => {
        if (!fold(dish.name).includes(fold(search.trim()))) return false;
        if (filter === "all") return true;
        if (filter === "no-price") return !isValued(dish);
        if (filter === "unverified") return openAllergens(dish).length > 0;
        return dish.group === filter;
      }),
    [dishes, search, filter],
  );
  // The button that opened a dialog goes away with a deleted dish; the message takes the focus.
  const message = useRef<HTMLParagraphElement>(null);
  useEffect(() => {
    if (message.current?.textContent && document.activeElement === document.body)
      message.current.focus();
  }, [restaurant]);
  const done = (text: string) => {
    setOpen(null);
    setSaid(text);
    reload();
  };

  return (
    <div className="edge pt-4 pb-16">
      <a href={to.restaurant(restaurant.id)} className="link">
        {restaurant.name}
      </a>
      <h1 className="mt-2">Thực đơn</h1>
      {restaurant.is_sample && (
        <div className="mt-3 max-w-2xl">
          <SampleNote />
        </div>
      )}
      <div className="mt-6 flex flex-wrap gap-3">
        <Button onClick={() => setOpen({ kind: "add" })}>Thêm món</Button>
        <Button look="line" onClick={() => setOpen({ kind: "csv" })}>
          Nhập từ file CSV
        </Button>
      </div>
      <p ref={message} tabIndex={-1} role="status" className="mt-3 min-h-6 text-gold-ink">
        {said}
      </p>

      {dishes.length === 0 ? (
        <Empty title="Thực đơn còn trống">
          Thêm từng món, hoặc nhập cả thực đơn từ một file CSV.
          {restaurant.tiers.length === 0 &&
            " Nên tạo hạng vé trước, để món được gắn vào vé ngay khi thêm."}
        </Empty>
      ) : (
        <>
          <div className="mt-2 grid gap-4 sm:grid-cols-[1fr_16rem]">
            <Field
              label="Tìm món"
              type="search"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
            <Select
              label="Lọc"
              value={filter}
              onChange={(event) => setFilter(event.target.value as Filter)}
            >
              <option value="all">Tất cả ({dishes.length})</option>
              <option value="no-price">
                Thiếu giá hoặc khối lượng ({dishes.filter((d) => !isValued(d)).length})
              </option>
              <option value="unverified">
                Còn chất dị ứng chưa rõ ({dishes.filter((d) => openAllergens(d).length > 0).length})
              </option>
              {GROUP_ORDER.map((group) => (
                <option key={group} value={group}>
                  {GROUPS[group]}
                </option>
              ))}
            </Select>
          </div>
          <p className="sr-only" role="status">
            {found.length} món
          </p>
          {found.length === 0 && <p className="py-8">Không có món nào khớp.</p>}
          <ul className="mt-4">
            {found.map((dish) => (
              <Row
                key={dish.id}
                dish={dish}
                tiers={restaurant.tiers.filter((t) => t.dish_ids.includes(dish.id)).length}
                onEdit={() => setOpen({ kind: "edit", dish })}
                onDelete={() => setOpen({ kind: "delete", dish })}
              />
            ))}
          </ul>
        </>
      )}

      {open?.kind === "add" && (
        <DishForm
          restaurant={restaurant}
          onClose={() => setOpen(null)}
          onSaved={done}
        />
      )}
      {open?.kind === "edit" && (
        <DishForm
          restaurant={restaurant}
          dish={open.dish}
          onClose={() => setOpen(null)}
          onSaved={done}
        />
      )}
      {open?.kind === "csv" && (
        <CsvImport restaurant={restaurant} onClose={() => setOpen(null)} onSaved={done} />
      )}
      {open?.kind === "delete" && (
        <Delete
          restaurant={restaurant.id}
          dish={open.dish}
          onClose={() => setOpen(null)}
          onDone={() => done(`Đã xóa ${open.dish.name}.`)}
        />
      )}
    </div>
  );
}

function Row({
  dish,
  tiers,
  onEdit,
  onDelete,
}: {
  dish: Dish;
  tiers: number;
  onEdit: () => void;
  onDelete: () => void;
}) {
  const contains = ALLERGEN_ORDER.filter((group) => dish.allergens[group] === "contains").length;
  const pending = openAllergens(dish).length;
  return (
    <li className="grid grid-cols-[56px_minmax(0,1fr)] items-center gap-x-4 border-b border-line py-3 sm:grid-cols-[64px_minmax(0,1fr)_auto]">
      <Plate dish={dish.name} sizes="64px" />
      <div>
        <h2 className="text-xl">{dish.name}</h2>
        <p className="text-sm text-soft">
          {dish.price ? `${price(dish.price.price_per_kg)}/kg` : "Chưa có giá"},{" "}
          {dish.portion_g ? `phần ${grams(dish.portion_g)}` : "chưa có khối lượng phần"}
          {tiers === 0 && ". Chưa thuộc vé nào"}
          {!dish.classification_confirmed && ". Nhóm món chưa xác nhận"}
        </p>
        <p className="text-sm text-soft">
          Dị ứng: {allergyLine(contains, pending)}
        </p>
      </div>
      <div className="flex max-sm:col-start-2">
        <Button look="quiet" className="max-sm:pl-0" onClick={onEdit}>
          Sửa<span className="sr-only"> {dish.name}</span>
        </Button>
        <Button look="quiet" onClick={onDelete}>
          Xóa<span className="sr-only"> {dish.name}</span>
        </Button>
      </div>
    </li>
  );
}

function allergyLine(contains: number, pending: number): string {
  const parts = [contains && `có ${contains} chất`, pending && `${pending} chất chưa rõ`].filter(Boolean);
  return parts.join(", ") || "đã hỏi hết, nhà hàng không báo chất nào";
}

function Delete({
  restaurant,
  dish,
  onClose,
  onDone,
}: {
  restaurant: string;
  dish: Dish;
  onClose: () => void;
  onDone: () => void;
}) {
  const [failure, setFailure] = useState<string>();
  const [deleting, setDeleting] = useState(false);
  const remove = () => {
    setDeleting(true);
    setFailure(undefined);
    api.deleteDish(restaurant, dish.id).then(onDone, (error: unknown) => {
      setDeleting(false);
      setFailure(explain(error));
    });
  };
  return (
    <Dialog
      title={`Xóa ${dish.name}?`}
      description="Món bị gỡ khỏi mọi hạng vé. Điều đã biết về dị ứng của món cũng mất, tạo lại thì phải hỏi lại từ đầu."
      onClose={onClose}
      busy={deleting}
    >
      {failure && (
        <p role="alert" className="mb-4 text-below">
          {failure}
        </p>
      )}
      <div className="flex flex-wrap gap-3">
        <Button look="danger" onClick={remove} disabled={deleting}>
          Xóa món
        </Button>
        <Button look="line" onClick={onClose} disabled={deleting}>
          Giữ lại
        </Button>
      </div>
    </Dialog>
  );
}

