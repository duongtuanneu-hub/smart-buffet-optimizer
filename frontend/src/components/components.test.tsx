import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import type { Conflict, Evaluation } from "@/api/client";
import { Balance } from "./balance";
import { Conflicts } from "./conflicts";
import { Stars } from "./stars";
import { Margin, Reason } from "./verdict";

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

describe("the balance", () => {
  it("gives the three amounts as text", () => {
    render(<Balance evaluation={evaluation} />);
    expect(screen.getByText("520.000đ")).toBeVisible();
    expect(screen.getByText("600.000đ")).toBeVisible();
    expect(screen.getByText("900.000đ")).toBeVisible();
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
