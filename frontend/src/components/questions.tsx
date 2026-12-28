import { useState } from "react";
import type { Allergen, Dish, Question, Restaurant } from "@/api/client";
import type { AtRestaurant } from "@/lib/session";
import { AnswerDialog } from "./answer-dialog";
import { DishForm } from "./dish-form";
import { Button } from "./ui/button";
import { Fold } from "./ui/fold";

interface Props {
  restaurant: Restaurant;
  questions: Question[];
  allergens: Allergen[];
  place: AtRestaurant;
  onPlace: (part: Partial<AtRestaurant>) => void;
  reload: () => void;
}

/** The question that can change the answer most is in view; the others fold (D-51). */
export function Questions(props: Props) {
  const [first, ...others] = props.questions;
  if (!first) return null;
  return (
    <section aria-labelledby="ask">
      <h2 id="ask">Nên hỏi nhà hàng trước khi mua</h2>
      <div className="mt-4 rounded-2xl bg-raise px-5 py-5 sm:px-7">
        <One {...props} question={first} large />
      </div>
      {others.length > 0 && (
        <div className="mt-4">
          <Fold title={`${others.length} câu khác, ít ảnh hưởng hơn`}>
            <ul className="grid gap-6">
              {others.map((question) => (
                <li key={question.topic + question.dish_ids.join()}>
                  <One {...props} question={question} />
                </li>
              ))}
            </ul>
          </Fold>
        </div>
      )}
    </section>
  );
}

function One({ question, large, ...props }: Props & { question: Question; large?: boolean }) {
  const { restaurant, place, onPlace, reload } = props;
  const [answering, setAnswering] = useState(false);
  const [weighing, setWeighing] = useState<Dish>();
  const asked = (topic: AtRestaurant["answered"][number], part: Partial<AtRestaurant> = {}) =>
    onPlace({ ...part, answered: [...new Set([...place.answered, topic])] });
  const topic = question.topic;
  const dishes = restaurant.dishes.filter((dish) => question.dish_ids.includes(dish.id));

  return (
    <>
      <p className={large ? "font-show text-2xl leading-snug" : ""}>{question.text}</p>
      <div className="mt-3 flex flex-wrap gap-3">
        {(topic === "allergens" || topic === "remaining_allergens") && (
          <Button look="line" onClick={() => setAnswering(true)}>
            Ghi câu trả lời
          </Button>
        )}
        {topic === "precooked" && (
          <>
            <Button look="line" onClick={() => asked(topic, { precooked: false })}>
              Hàng sống
            </Button>
            <Button look="line" onClick={() => asked(topic, { precooked: true })}>
              Hàng hấp sẵn
            </Button>
          </>
        )}
        {topic === "portion_limit" && (
          <>
            {[1, 2].map((limit) => (
              <Button
                key={limit}
                look="line"
                onClick={() => asked(topic, { maxPortions: limit })}
              >
                Tối đa {limit} phần
              </Button>
            ))}
            <Button look="line" onClick={() => asked(topic, { maxPortions: null })}>
              Không giới hạn
            </Button>
          </>
        )}
        {topic === "price_includes" && (
          <Button look="line" onClick={() => asked(topic)}>
            Đã hỏi xong
          </Button>
        )}
        {topic === "portion_weight" &&
          dishes.map((dish) => (
            <Button key={dish.id} look="line" onClick={() => setWeighing(dish)}>
              Nhập khối lượng {dish.name}
            </Button>
          ))}
      </div>
      {answering && (
        <AnswerDialog
          restaurant={restaurant}
          question={question}
          allergens={props.allergens}
          onClose={() => setAnswering(false)}
          onSaved={() => {
            setAnswering(false);
            reload();
          }}
        />
      )}
      {weighing && (
        <DishForm
          restaurant={restaurant}
          dish={weighing}
          onClose={() => setWeighing(undefined)}
          onSaved={() => {
            setWeighing(undefined);
            reload();
          }}
        />
      )}
    </>
  );
}
