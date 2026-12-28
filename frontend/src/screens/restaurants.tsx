import { useState } from "react";
import { api, ApiError } from "@/api/client";
import { Empty, Problem, Waiting } from "@/components/feedback";
import { Button } from "@/components/ui/button";
import { Field } from "@/components/ui/field";
import { fold } from "@/lib/format";
import { explain } from "@/lib/labels";
import { go, to } from "@/lib/router";
import { useRequest } from "@/lib/use-request";

export function Restaurants() {
  const [search, setSearch] = useState("");
  const request = useRequest("all", "all", async (signal) => {
    const first = await api.restaurants(0, signal);
    const items = [...first.items];
    while (items.length < first.total) {
      const next = await api.restaurants(items.length, signal);
      if (!next.items.length) break;
      items.push(...next.items);
    }
    return items;
  });
  const found = request.data?.filter((item) => fold(item.name).includes(fold(search)));
  return (
    <div className="edge pt-6 pb-16">
      <h1>Bạn định ăn ở đâu?</h1>
      <div className="mt-8 grid gap-x-16 gap-y-12 lg:grid-cols-[1.4fr_1fr]">
        <section aria-label="Nhà hàng đã lưu">
          {request.error ? <Problem error={request.error} onRetry={request.retry} /> : null}
          {!request.data && !request.error && <Waiting what="Đang đọc danh sách…" />}
          {request.data && request.data.length > 6 && (
            <Field
              label="Tìm nhà hàng"
              type="search"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          )}
          {request.data?.length === 0 && (
            <Empty title="Chưa có nhà hàng nào">Tạo nhà hàng đầu tiên bằng ô bên cạnh.</Empty>
          )}
          {found && found.length === 0 && search && <p className="py-6">Không có tên nào khớp.</p>}
          <ul>
            {found?.map((item) => (
              <li key={item.id} className="border-b border-line">
                <a href={to.restaurant(item.id)} className="group block py-4">
                  <span className="font-show text-2xl group-hover:underline">{item.name}</span>
                  <span className="block text-sm text-soft">
                    {item.tier_count} hạng vé, {item.dish_count} món
                    {item.is_sample && ". Dữ liệu mẫu, hư cấu"}
                  </span>
                </a>
              </li>
            ))}
          </ul>
        </section>
        <NewRestaurant />
      </div>
    </div>
  );
}

function NewRestaurant() {
  const [name, setName] = useState("");
  const [problem, setProblem] = useState<string>();
  const [saving, setSaving] = useState(false);
  return (
    <form
      noValidate
      onSubmit={(event) => {
        event.preventDefault();
        if (!name.trim()) return setProblem("Nhập tên nhà hàng.");
        setSaving(true);
        api.createRestaurant(name).then(
          (restaurant) => go(to.restaurant(restaurant.id)),
          (error: unknown) => {
            setSaving(false);
            const taken = error instanceof ApiError && error.code === "conflict";
            setProblem(taken ? "Đã có nhà hàng tên này trong danh sách." : explain(error));
          },
        );
      }}
    >
      <h2>Chưa có trong danh sách</h2>
      <p className="mt-2 mb-4 text-soft">Tạo nhà hàng, rồi thêm giá vé và thực đơn.</p>
      <Field
        label="Tên nhà hàng"
        value={name}
        maxLength={200}
        autoComplete="off"
        problem={problem}
        onChange={(event) => {
          setName(event.target.value);
          setProblem(undefined);
        }}
      />
      <Button type="submit" className="mt-4" disabled={saving}>
        Tạo nhà hàng
      </Button>
    </form>
  );
}
