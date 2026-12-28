import { useRef, useState } from "react";
import { api, type Conflict, type CsvPreview, type DishIn, type Restaurant } from "@/api/client";
import { price } from "@/lib/format";
import { explain, GROUPS } from "@/lib/labels";
import { Conflicts, saveOrAsk } from "./conflicts";
import { Button } from "./ui/button";
import { Dialog } from "./ui/dialog";
import { Check } from "./ui/field";
import { Fold } from "./ui/fold";

const EXAMPLE = `ten_mon,nhom,gia_kg,gram_phan,ty_le_an_duoc
Ghẹ hấp,giap_xac,769000,125,35
Ba chỉ bò,thit,365000,60,100
Rau muống xào,rau,,80,`;

export function CsvImport({
  restaurant,
  onClose,
  onSaved,
}: {
  restaurant: Restaurant;
  onClose: () => void;
  onSaved: (message: string) => void;
}) {
  const [preview, setPreview] = useState<CsvPreview>();
  const [tiers, setTiers] = useState(restaurant.tiers.map((tier) => tier.id));
  const [asked, setAsked] = useState<{ dishes: DishIn[]; conflicts: Conflict[] }>();
  const [failure, setFailure] = useState<string>();
  const [busy, setBusy] = useState(false);
  const fail = (error: unknown) => {
    setBusy(false);
    setFailure(explain(error));
  };

  const newest = useRef(0);
  function read(file: File | undefined) {
    if (!file) return;
    const mine = ++newest.current;
    setPreview(undefined);
    setFailure(undefined);
    setBusy(true);
    api.previewCsv(file).then(
      (result) => {
        if (mine !== newest.current) return; // another file was chosen meanwhile
        setBusy(false);
        setPreview(result);
      },
      (error: unknown) => {
        if (mine === newest.current) fail(error);
      },
    );
  }

  function save(dishes: DishIn[]) {
    setBusy(true);
    setFailure(undefined);
    saveOrAsk(restaurant.id, dishes).then((conflicts) => {
      setBusy(false);
      if (conflicts.length) setAsked({ dishes, conflicts });
      else {
        const skipped = dishes.filter((dish) => dish.on_duplicate === "skip").length;
        onSaved(
          `Đã lưu ${dishes.length - skipped} món từ file${skipped ? `, giữ nguyên ${skipped} món cũ` : ""}.`,
        );
      }
    }, fail);
  }

  return (
    <Dialog title="Nhập thực đơn từ CSV" onClose={onClose} busy={busy}>
      {failure && (
        <p role="alert" className="mb-4 text-below">
          {failure}
        </p>
      )}
      {asked ? (
        <Conflicts
          key={JSON.stringify(asked.conflicts)}
          dishes={asked.dishes}
          conflicts={asked.conflicts}
          existingNames={restaurant.dishes.map((dish) => dish.name)}
          saving={busy}
          onDecided={save}
        />
      ) : (
        <>
          <label className="block">
            <span className="mb-1.5 block font-semibold">Chọn file CSV (UTF-8, tối đa 2 MB)</span>
            <input
              type="file"
              disabled={busy}
              accept=".csv,text/csv"
              className="field file:mr-4 file:rounded-full file:border-0 file:bg-act file:px-4 file:py-1.5 file:font-semibold file:text-on-act"
              onClick={(event) => {
                event.currentTarget.value = ""; // a corrected file has the same name
              }}
              onChange={(event) => read(event.target.files?.[0])}
            />
          </label>
          {!preview && (
            <div className="mt-5">
              <Fold title="File cần có những cột nào?">
                <pre className="overflow-x-auto rounded-lg bg-raise p-4 text-sm">{EXAMPLE}</pre>
                <p className="mt-3 text-sm text-soft">
                  Nhóm là một trong: giap_xac, nhuyen_the, ca, thit, rau, tinh_bot, dimsum,
                  trang_mieng. Chưa biết giá hoặc khối lượng thì để trống, đừng ghi 0.
                </p>
              </Fold>
            </div>
          )}
          {preview && (
            <div className="mt-6">
              <h3>Đọc được {preview.dishes.length} món. Chưa lưu gì.</h3>
              {(preview.errors.length > 0 || preview.duplicates.length > 0) && (
                <div className="mt-3 rounded-xl border-[1.5px] border-gold px-4 py-3">
                  <p className="font-semibold">
                    Bỏ qua {preview.errors.length + preview.duplicates.length} dòng
                  </p>
                  <ul className="mt-1 text-sm">
                    {preview.errors.map((row, i) => (
                      <li key={i}>
                        Dòng {row.line}
                        {row.column && `, cột ${row.column}`}: {row.message}
                      </li>
                    ))}
                    {preview.duplicates.map((row) => (
                      <li key={`d${row.line}`}>
                        Dòng {row.line}: {row.name} đã có ở dòng phía trên
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              <ul className="mt-3 max-h-72 overflow-y-auto border-y border-line" tabIndex={0} aria-label="Món đọc được">
                {preview.dishes.map((dish) => (
                  <li key={dish.line} className="border-b border-line py-2.5 last:border-0">
                    <b>{dish.name}</b>
                    <span className="block text-sm text-soft">
                      {GROUPS[dish.group]},{" "}
                      {dish.price_per_kg ? `${price(dish.price_per_kg)}/kg` : "chưa có giá"},{" "}
                      {dish.portion_g ? `${dish.portion_g} g` : "chưa có khối lượng"}
                    </span>
                  </li>
                ))}
              </ul>
              {restaurant.tiers.length > 0 && (
                <fieldset className="mt-4">
                  <legend className="font-semibold">Các món này có trong vé</legend>
                  {restaurant.tiers.map((tier) => (
                    <Check
                      key={tier.id}
                      label={tier.name}
                      checked={tiers.includes(tier.id)}
                      onChange={(event) =>
                        setTiers(
                          event.target.checked
                            ? [...tiers, tier.id]
                            : tiers.filter((id) => id !== tier.id),
                        )
                      }
                    />
                  ))}
                </fieldset>
              )}
              <p className="mt-3 text-sm text-soft">
                Món từ file chưa có thông tin dị ứng nào, nên bị loại với người khai dị ứng cho tới
                khi bạn hỏi nhà hàng.
              </p>
              <Button
                className="mt-4"
                disabled={busy || preview.dishes.length === 0}
                onClick={() =>
                  save(
                    preview.dishes.map((dish) => ({
                      name: dish.name,
                      group: dish.group,
                      price_per_kg: dish.price_per_kg,
                      portion_g: dish.portion_g,
                      edible_ratio: dish.edible_ratio,
                      tier_ids: tiers,
                    })),
                  )
                }
              >
                Lưu {preview.dishes.length} món
              </Button>
            </div>
          )}
        </>
      )}
    </Dialog>
  );
}
