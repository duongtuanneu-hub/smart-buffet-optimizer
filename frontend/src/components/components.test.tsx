import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api, type Conflict, type Dish, type Evaluation, type Restaurant } from "@/api/client";
import { Balance } from "./balance";
import { Conflicts } from "./conflicts";
import { DishForm } from "./dish-form";
import { Notes } from "./feedback";
import { Stars } from "./stars";
import { Margin, Reason } from "./verdict";

afterEach(() => {
  vi.restoreAllMocks();
});

const evaluation = {
  verdict: "worth_it",
  provisional: false,
  gaps: [],
  payable_price: 500_000,
  margin: 100_000,
  reference_value: { low: 520_000, base: 600_000, high: 900_000 },
} as unknown as Evaluation;
const lacking = {
  ...evaluation,
  verdict: "insufficient_data",
  provisional: true,
  gaps: [{ code: "allergens_unverified", message: "3 món chưa hỏi." }],
} as Evaluation;

describe("a result without enough data", () => {
  it("shows why, and no amount that looks like an answer", () => {
    const { container } = render(
      <>
        <Reason evaluation={lacking} />
        <Margin evaluation={lacking} />
        <Balance evaluation={lacking} />
      </>,
    );
    expect(screen.getByText("3 món chưa hỏi.")).toBeVisible();
    expect(container).not.toHaveTextContent("đ thấp");
    expect(container).not.toHaveTextContent("600.000");
  });
});

describe("notes of two tickets", () => {
  it("say which ticket they are about, unless they are about both", () => {
    const [one, two] = [["Chung.", "Thiếu 3 món."], ["Chung.", "Thiếu 1 món."]].map(
      (notes) => ({ ...evaluation, notes }) as Evaluation,
    );
    if (!one || !two) throw new Error("two evaluations");
    render(<Notes evaluations={[one, two]} names={["Vé A", "Vé B"]} sample={false} />);
    const lines = screen.getAllByRole("listitem").map((line) => line.textContent);
    expect(lines).toEqual(["Chung.", "Vé A: Thiếu 3 món.", "Vé B: Thiếu 1 món."]);
  });
});

describe("the balance", () => {
  it("gives the three amounts as text", () => {
    render(<Balance evaluation={evaluation} />);
    expect(screen.getByText("520.000đ")).toBeVisible();
    expect(screen.getByText("600.000đ")).toBeVisible();
    expect(screen.getByText("900.000đ")).toBeVisible();
  });
});

describe("editing a dish", () => {
  const dish = {
    id: "mi",
    name: "Mì xào",
    group: "starch",
    classification_confirmed: true,
    price: null,
    precooked_price: null,
    portion_g: 100,
    edible_ratio: 1,
    max_portions: null,
    allergens: {},
  } as unknown as Dish;
  const restaurant = { id: "r", name: "R", tiers: [], dishes: [dish] } as unknown as Restaurant;
  const start = () => {
    const update = vi
      .spyOn(api, "updateDish")
      .mockImplementation((_r, _d, patch) => Promise.resolve({ ...dish, ...patch } as Dish));
    const record = vi
      .spyOn(api, "recordAllergen")
      .mockImplementation((_r, now, group, status) =>
        Promise.resolve({ ...now, allergens: { ...now.allergens, [group]: status } }),
      );
    const onSaved = vi.fn();
    const onClose = vi.fn();
    render(<DishForm restaurant={restaurant} dish={dish} onClose={onClose} onSaved={onSaved} />);
    return { update, record, onSaved, onClose };
  };
  const answer = () => userEvent.selectOptions(screen.getByLabelText("Sữa"), "not_reported");
  const save = () => userEvent.click(screen.getByRole("button", { name: "Lưu món" }));

  it("never carries an allergy answer over to another name", async () => {
    const { update, record, onSaved } = start();
    await answer();
    await userEvent.type(screen.getByLabelText("Tên món"), " tôm");
    await save();
    expect(update).toHaveBeenCalledWith("r", "mi", { name: "Mì xào tôm" });
    expect(record).not.toHaveBeenCalled();
    expect(onSaved).toHaveBeenCalledWith("Đã lưu Mì xào tôm.");
  });
  it("keeps the answers of a dish that stays the same", async () => {
    const { record } = start();
    await answer();
    await save();
    expect(record).toHaveBeenCalledWith("r", dish, "milk", "not_reported");
  });
  it("tells the server which dish was asked about when somebody else renamed it", async () => {
    const { update, record } = start();
    update.mockResolvedValue({ ...dish, name: "Mì xào tôm", portion_g: 120 });
    await answer();
    await userEvent.type(screen.getByLabelText("Một phần nặng (gram)"), "0");
    await save();
    expect(record.mock.calls[0]?.[1]).toMatchObject({ id: "mi", name: "Mì xào", group: "starch" });
  });
  it("says so when an answer goes against what the dish is known to contain", async () => {
    const { update, record, onSaved } = start();
    update.mockResolvedValue({ ...dish, allergens: { milk: "contains" } } as Dish);
    await answer();
    await userEvent.type(screen.getByLabelText("Một phần nặng (gram)"), "0");
    await save();
    expect(record).not.toHaveBeenCalled();
    expect(onSaved.mock.calls[0]?.[0]).toContain("Không ghi câu trả lời về Sữa");
  });
  it("cannot be closed while it is being saved", async () => {
    const { update, onClose } = start();
    update.mockReturnValue(new Promise(() => undefined));
    await userEvent.type(screen.getByLabelText("Một phần nặng (gram)"), "0");
    await save();
    await userEvent.keyboard("{Escape}");
    expect(screen.getByRole("button", { name: "Đóng" })).toBeDisabled();
    expect(onClose).not.toHaveBeenCalled();
  });
});

describe("stars", () => {
  it("can be set with the keyboard", async () => {
    const onChange = vi.fn();
    render(<Stars dish="Mực" value={3} onChange={onChange} />);
    const group = screen.getByRole("group", { name: "Mức yêu thích Mực" });
    await userEvent.click(within(group).getByRole("radio", { name: "5 sao" }));
    expect(onChange).toHaveBeenCalledWith(5);
  });
});

describe("dishes that already exist", () => {
  const conflict: Conflict = {
    index: 0,
    existing_dish_id: "x",
    existing_name: "Ghẹ hấp",
    would_change: ["price_per_kg"],
    answers_to_ask_again: ["milk"],
  };
  const setup = () => {
    const onDecided = vi.fn();
    render(
      <Conflicts
        dishes={[{ name: "Ghẹ hấp", group: "crustacean" }]}
        conflicts={[conflict]}
        existingNames={["Ghẹ hấp", "Cua"]}
        saving={false}
        onDecided={onDecided}
      />,
    );
    return onDecided;
  };
  const save = () => userEvent.click(screen.getByRole("button", { name: /Lưu theo/ }));

  it("are never replaced without a decision", async () => {
    const onDecided = setup();
    await save();
    expect(onDecided).not.toHaveBeenCalled();
    expect(screen.getByRole("alert")).toHaveTextContent("Còn 1 món");
  });
  it("say which allergy answers an update throws away", async () => {
    const onDecided = setup();
    await userEvent.click(screen.getByRole("radio", { name: "Cập nhật món cũ" }));
    expect(screen.getByText(/Phải hỏi lại nhà hàng về/)).toHaveTextContent("Sữa");
    await save();
    expect(onDecided.mock.calls[0]?.[0][0]).toMatchObject({ on_duplicate: "update" });
  });
  it("need an unused name to become another dish", async () => {
    const onDecided = setup();
    await userEvent.click(screen.getByRole("radio", { name: "Tạo món khác tên" }));
    await userEvent.type(screen.getByLabelText("Tên món mới"), "cua");
    await save();
    expect(onDecided).not.toHaveBeenCalled();
    await userEvent.type(screen.getByLabelText("Tên món mới"), " rang me");
    await save();
    expect(onDecided.mock.calls[0]?.[0][0]).toMatchObject({
      on_duplicate: "create",
      new_name: "cua rang me",
    });
  });
});
