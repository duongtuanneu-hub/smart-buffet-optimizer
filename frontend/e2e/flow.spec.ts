import { checkAccessibility, expect, open, SAMPLE, test } from "./helpers";

const CSV = `ten_mon,nhom,gia_kg,gram_phan,ty_le_an_duoc
Ba chỉ bò nướng,thit,365000,60,100
Rau muống xào tỏi,rau,40000,80,100
Mực nướng,nhuyen_the,498000,60,70
Dòng sai,rong,1,1,1`;

test("from an empty restaurant to a verdict, a what-if and a comparison", async ({ page }, info) => {
  const name = `Quán ${info.project.name}`;
  await open(page, "#/");
  await page.getByRole("link", { name: "Kiểm tra vé của tôi" }).click();
  await page.getByRole("button", { name: "Tạo nhà hàng" }).click();
  await expect(page.getByText("Nhập tên nhà hàng.")).toBeVisible();
  await page.getByLabel("Tên nhà hàng").fill(name);
  await page.getByRole("button", { name: "Tạo nhà hàng" }).click();
  await expect(page.getByRole("heading", { level: 1, name })).toBeVisible();

  for (const [tier, list] of [
    ["Buffet trưa", "149000"],
    ["Buffet tối", "199.000"],
  ] as const) {
    await page.getByRole("button", { name: "Thêm hạng vé" }).click();
    const dialog = page.getByRole("dialog");
    await dialog.getByLabel("Tên vé").fill(tier);
    await dialog.getByLabel("Giá niêm yết").fill(list);
    if (tier === "Buffet trưa") await checkAccessibility(page);
    await dialog.getByRole("button", { name: "Lưu hạng vé" }).click();
    await expect(page.getByRole("heading", { name: tier })).toBeVisible();
  }

  await page.getByRole("link", { name: "Nhập thực đơn" }).click();
  await page.getByRole("button", { name: "Nhập từ file CSV" }).click();
  const file = { name: "menu.csv", mimeType: "text/csv", buffer: Buffer.from(CSV) };
  await page.getByLabel(/Chọn file CSV/).setInputFiles(file);
  await expect(page.getByText("Đọc được 3 món. Chưa lưu gì.")).toBeVisible();
  await expect(page.getByText(/Dòng 5/)).toBeVisible();
  await checkAccessibility(page);
  await page.screenshot({ path: `shots/${info.project.name}-light-csv.png` });
  await page.getByRole("button", { name: "Lưu 3 món" }).click();
  await expect(page.getByText("Đã lưu 3 món từ file.")).toBeVisible();

  // The same file again: nothing is replaced without a decision.
  await page.getByRole("button", { name: "Nhập từ file CSV" }).click();
  await page.getByLabel(/Chọn file CSV/).setInputFiles(file);
  await page.getByRole("button", { name: "Lưu 3 món" }).click();
  await expect(page.getByText(/3 món trùng tên/)).toBeVisible();
  await checkAccessibility(page);
  await page.getByRole("button", { name: "Giữ món cũ cho tất cả" }).click();
  await page.getByRole("button", { name: "Lưu theo lựa chọn này" }).click();
  await expect(page.getByText("giữ nguyên 3 món cũ")).toBeVisible();

  // By hand, then edited and deleted.
  await page.getByRole("button", { name: "Thêm món", exact: true }).click();
  await page.getByLabel("Tên món").fill("Nấm nướng");
  await page.getByLabel("Nhóm món").selectOption("vegetable");
  await page.getByLabel("Giá nguyên liệu").fill("90000");
  await page.getByLabel("Một phần nặng").fill("70");
  await page.getByRole("button", { name: "Lưu món" }).click();
  await page.getByRole("button", { name: "Sửa Nấm nướng" }).click();
  await page.getByLabel("Giá nguyên liệu").fill("95000");
  await checkAccessibility(page);
  await page.getByRole("button", { name: "Lưu món" }).click();
  await expect(page.getByText("95.000đ/kg")).toBeVisible();
  await page.getByRole("button", { name: "Xóa Nấm nướng" }).click();
  await page.getByRole("button", { name: "Xóa món" }).click();
  await expect(page.getByRole("heading", { name: "Nấm nướng" })).toHaveCount(0);

  await page.getByRole("link", { name }).click();
  await page.getByRole("link", { name: "Kiểm tra vé Buffet tối" }).click();
  await page.getByRole("radio", { name: /Ăn khỏe/ }).click();
  await page.getByRole("button", { name: "Xem kết quả" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(/đáng|Chưa đủ dữ liệu/i);
  await expect(page.getByRole("heading", { name: "Ba chỉ bò nướng" })).toBeVisible();

  await page.getByRole("link", { name: "Thử đổi sức ăn, giá vé" }).click();
  const after = page.getByRole("region", { name: "Nếu đổi" });
  await expect(after).toContainText("199.000đ");
  await page.getByRole("slider", { name: "Giá vé phải trả" }).press("End");
  await expect(after).toContainText("300.000đ");
  await expect(page.getByRole("region", { name: "Hiện tại" })).toContainText("199.000đ");

  await page.getByRole("link", { name: "Kết quả vé Buffet tối" }).click();
  await page.getByRole("link", { name: "So với vé khác" }).click();
  await expect(page.getByText(/Buffet tối đắt hơn Buffet trưa 50.000đ/)).toBeVisible();
});

test("the numbers on the screen are the API's", async ({ page }) => {
  const answered = page.waitForResponse((r) => r.url().endsWith("/api/v1/advice"));
  await open(page, `${SAMPLE}/ket-qua`);
  const { evaluation } = await (await answered).json();
  const shown = (n: number) => `${new Intl.NumberFormat("vi-VN").format(Math.round(n / 1000) * 1000)}đ`;
  for (const amount of Object.values(evaluation.reference_value as Record<string, number>))
    await expect(page.getByText(shown(amount)).first()).toBeVisible();
  for (const dish of evaluation.menu)
    await expect(page.getByRole("heading", { name: dish.dish_name })).toBeVisible();
});

test("an allergy removes dishes at once, and an answer brings the next question", async ({ page }, info) => {
  await open(page, "#/nha-hang/chua-hoi/ve/premium/ho-so");
  const allergy = info.project.name === "mobile" ? "Trứng" : "Sữa"; // each project asks its own
  await page.getByRole("checkbox", { name: allergy }).check();
  await page.getByRole("button", { name: "Xem kết quả" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Chưa đủ dữ liệu");
  await expect(page.getByText(/thấp hơn giá vé|cao hơn giá vé/)).toHaveCount(0);
  await page.screenshot({ path: `shots/${info.project.name}-light-allergy.png`, fullPage: true });
  await checkAccessibility(page);

  const ask = page.getByRole("region", { name: "Nên hỏi nhà hàng trước khi mua" });
  const before = await ask.locator("p").first().innerText();
  await ask.getByRole("button", { name: "Ghi câu trả lời" }).first().click();
  const dialog = page.getByRole("dialog");
  await checkAccessibility(page);
  await dialog.getByRole("radio", { name: "Có", exact: true }).first().click();
  await dialog.getByRole("button", { name: "Lưu câu trả lời" }).click();
  await expect(dialog).toHaveCount(0);
  await expect(ask.locator("p").first()).not.toHaveText(before);
  await expect(page.locator("#ask")).toBeFocused();
});

test("an old answer never lands on a new allergy", async ({ page }) => {
  // The first calculation is held back until the second one is on the screen.
  let release = () => {};
  const held = new Promise<void>((resolve) => (release = resolve));
  let calls = 0;
  await page.route("**/api/v1/advice", async (route) => {
    if (++calls === 1) await held;
    await route.continue().catch(() => {});
  });
  await open(page, `${SAMPLE}/ho-so`);
  await page.getByRole("button", { name: "Xem kết quả" }).click();
  await expect.poll(() => calls).toBe(1);
  await page.getByRole("link", { name: "Sửa hồ sơ" }).click();
  await page.getByRole("checkbox", { name: /Giáp xác/ }).check();
  await page.getByRole("checkbox", { name: /Nhuyễn thể/ }).check();
  await page.getByRole("button", { name: "Xem kết quả" }).click();
  await expect(page.getByText(/Đã loại món có hoặc chưa rõ về/)).toBeVisible();
  release();
  await page.waitForTimeout(300);
  const band = page.getByRole("region", { name: /Nên ăn gì|đủ thông tin/ });
  for (const dish of ["Tôm sú", "Ghẹ", "Cua", "Hàu", "Ốc hương", "Mực"])
    await expect(band.getByRole("heading", { name: dish })).toHaveCount(0);
});

test("nothing about the diner is kept", async ({ page, context }) => {
  const addresses: string[] = [];
  page.on("request", (request) => addresses.push(request.url()));
  await open(page, `${SAMPLE}/ho-so`);
  await page.getByRole("checkbox", { name: /Giáp xác/ }).check();
  await page.getByRole("radio", { name: /Ăn khỏe/ }).click();
  await page.getByRole("button", { name: "Xem kết quả" }).click();
  await expect(page.getByText(/Đã loại món/)).toBeVisible();
  await page.getByRole("button", { name: /Dùng nền/ }).click();
  const kept = await page.evaluate(() => ({ ...window.localStorage, ...window.sessionStorage }));
  expect(Object.keys(kept)).toEqual(["sbo-theme"]);
  expect(await context.cookies()).toEqual([]);
  for (const address of [...addresses, page.url()].filter((a) => !a.includes("/assets/")))
    expect(address).not.toMatch(/crustacean|allerg|600|capacity/);

  // Forgotten also means: no result until the allergies are declared again.
  for (const screen of ["thu-thay-doi", "so-sanh", "ket-qua"]) {
    await page.goto(`/${SAMPLE}/${screen}`);
    await page.reload();
    await expect(page.getByText(/Hồ sơ không được lưu, nên hãy khai lại/)).toBeVisible();
    await expect(page.getByRole("checkbox", { name: /Giáp xác/ })).not.toBeChecked();
    await expect(page.getByRole("heading", { name: "Cua hấp bia" })).toHaveCount(0);
    await expect(page).toHaveTitle(/^Bạn ăn thế nào/);
  }
  await page.getByRole("button", { name: "Xem kết quả" }).click();
  await expect(page.getByText("Bạn chưa khai dị ứng nào.")).toBeVisible();
  await expect(page.getByRole("main")).toBeFocused();
  await expect(page).toHaveTitle(/^Kết quả/);
});

test("a dish the diner cannot eat is no advantage of a ticket", async ({ page }) => {
  await open(page, `${SAMPLE}/ho-so`);
  await page.getByRole("checkbox", { name: /Giáp xác/ }).check();
  await page.getByRole("button", { name: "Xem kết quả" }).click();
  await expect(page.getByText(/Đã loại món/)).toBeVisible();
  await page.goto(`/${SAMPLE}/so-sanh`);
  await expect(page.getByText(/^Chỉ có ở vé Premium/)).not.toContainText("Cua");
  await expect(page.getByText(/không tính cho bạn/).first()).toContainText("Cua hấp bia");
  await expect(page.getByText(/nhiễm chéo/).first()).toBeVisible();
});

test("a general answer is shown and can be taken back", async ({ page }) => {
  await open(page, `${SAMPLE}/ket-qua`);
  await page.getByRole("button", { name: "Hàng hấp sẵn" }).click();
  await expect(page.getByText("Đang tính theo: hàng hấp sẵn.")).toBeVisible();
  await expect(page.locator("#ask")).toBeFocused();
  await page.getByRole("button", { name: "Bỏ câu trả lời này" }).click();
  await expect(page.getByRole("button", { name: "Hàng hấp sẵn" })).toBeVisible();
});

test("an answer with unchanged assumptions still removes the question", async ({ page }) => {
  await open(page, `${SAMPLE}/ket-qua`);
  const raw = page.getByRole("button", { name: "Hàng sống" });
  await raw.click();
  await expect(page.getByText("Đang tính theo: hàng sống.")).toBeVisible();
  await expect(raw).toHaveCount(0);
  await page.getByRole("button", { name: "Bỏ câu trả lời này" }).click();
  await expect(raw).toBeVisible();
});

test("works with the keyboard alone", async ({ page }) => {
  await open(page, "#/");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Tới nội dung chính" })).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("main")).toBeFocused();
  await open(page, `${SAMPLE}/ket-qua`);
  const slider = page.getByRole("slider", { name: "Sức ăn của bạn" });
  await slider.focus();
  await page.keyboard.press("ArrowRight");
  await expect(slider).toHaveAttribute("aria-valuetext", "460 g");
  await open(page, "#/nha-hang/mau");
  const add = page.getByRole("button", { name: "Thêm hạng vé" });
  await add.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(add).toBeFocused();
});

test("a lost connection says so and recovers", async ({ page }) => {
  await page.route("**/api/v1/advice", (route) => route.abort());
  await open(page, `${SAMPLE}/ho-so`);
  await page.getByRole("button", { name: "Xem kết quả" }).click();
  await expect(page.getByRole("alert")).toContainText("Không kết nối được");
  await page.unroute("**/api/v1/advice");
  await page.getByRole("button", { name: "Thử lại" }).click();
  await expect(page.getByRole("alert")).toHaveCount(0);
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
});

test("less motion is respected", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await open(page, `${SAMPLE}/ket-qua`);
  const seconds = await page
    .locator(".beam-arm")
    .evaluate((arm) => Number.parseFloat(getComputedStyle(arm).transitionDuration));
  expect(seconds).toBeLessThan(0.01);
});
