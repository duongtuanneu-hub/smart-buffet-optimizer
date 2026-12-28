import { useState } from "react";
import { api, type Evaluation } from "@/api/client";
import { Balance } from "@/components/balance";
import { Plate } from "@/components/plate";
import { Button } from "@/components/ui/button";
import { Slider } from "@/components/ui/slider";
import { grams } from "@/lib/format";
import { HEADLINES } from "@/lib/labels";
import { to } from "@/lib/router";
import { CAPACITY } from "@/lib/session";
import { useRequest } from "@/lib/use-request";

export function Home() {
  const sample = useRequest("sample", "sample", async (signal) => {
    const page = await api.restaurants(0, signal);
    const found = page.items.find((item) => item.is_sample && item.tier_count > 1);
    return found ? api.restaurant(found.id, signal) : null;
  });
  const restaurant = sample.data;
  const tier = restaurant?.tiers.at(-1);
  return (
    <>
      <section className="edge grid items-center gap-x-14 gap-y-8 pt-6 pb-12 lg:grid-cols-[1.1fr_1fr] lg:pt-10">
        <div>
          <h1>Vé buffet này có đáng với bạn không?</h1>
          <p className="mt-4 max-w-xl text-lg">
            Biết trước khi mua: phần bạn thực sự ăn được đáng giá bao nhiêu so với giá vé, theo sức
            ăn, sở thích và dị ứng của bạn.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Button asChild>
              <a href={to.restaurants}>Kiểm tra vé của tôi</a>
            </Button>
            {restaurant && tier && (
              <Button asChild look="line">
                <a href={to.ticket(restaurant.id, tier.id, "profile")}>Thử với nhà hàng mẫu</a>
              </Button>
            )}
          </div>
        </div>
        <div className="grid grid-cols-[1.7fr_1fr] items-center gap-4 max-lg:max-w-md">
          <Plate dish="Sashimi cá hồi" className="row-span-2" sizes="320px" />
          <Plate dish="Ba chỉ bò nướng" sizes="190px" />
          <Plate dish="Rau muống xào tỏi" sizes="190px" />
        </div>
      </section>
      {restaurant && tier && (
        <Demo restaurant={restaurant.id} tier={tier.id} name={`${restaurant.name}, vé ${tier.name}`} />
      )}
    </>
  );
}

/** The real calculation on the sample restaurant, not a drawing of it. */
function Demo({ restaurant, tier, name }: { restaurant: string; tier: string; name: string }) {
  const [capacity, setCapacity] = useState(450);
  const request = useRequest(
    String(capacity),
    "demo",
    (signal) =>
      api.evaluations(
        { restaurant_id: restaurant, tier_id: tier, profile: { capacity_g: capacity } },
        signal,
      ),
    120,
  );
  const evaluation: Evaluation | undefined = request.data?.evaluations[0];
  if (!evaluation) return null;
  return (
    <section className="border-t border-line bg-raise py-12" aria-labelledby="demo">
      <div className="edge grid gap-x-14 gap-y-8 lg:grid-cols-2">
        <div>
          <h2 id="demo">Kéo thử: ăn bao nhiêu thì đáng?</h2>
          <p className="mt-2 text-soft">Ví dụ với {name}. Nhà hàng này là hư cấu.</p>
          <div className="mt-6">
            <Slider
              label="Sức ăn"
              value={capacity}
              text={grams(capacity)}
              {...CAPACITY}
              onChange={setCapacity}
            />
          </div>
        </div>
        <div>
          <p className="mb-4 font-show text-3xl" role="status">
            {HEADLINES[evaluation.verdict]}
          </p>
          <Balance evaluation={evaluation} />
        </div>
      </div>
    </section>
  );
}
