import { checkAccessibility, checkNoSidewaysScroll, expect, open, SAMPLE, test } from "./helpers";

const SCREENS = {
  home: "#/",
  restaurants: "#/nha-hang",
  restaurant: "#/nha-hang/mau",
  menu: "#/nha-hang/mau/thuc-don",
  profile: `${SAMPLE}/ho-so`,
  result: `${SAMPLE}/ket-qua`,
  "what-if": `${SAMPLE}/thu-thay-doi`,
  compare: `${SAMPLE}/so-sanh`,
  about: "#/gioi-thieu",
  missing: "#/khong-co",
};

for (const theme of ["light", "dark"] as const) {
  test.describe(theme, () => {
    test.use({ colorScheme: theme });
    for (const [name, hash] of Object.entries(SCREENS)) {
      test(name, async ({ page }, info) => {
        await open(page, hash);
        await page.waitForLoadState("networkidle");
        await expect(page.getByText(/^Đang /)).toHaveCount(0);
        await expect(page.locator("html")).toHaveAttribute("data-theme", theme);
        await checkNoSidewaysScroll(page);
        await checkAccessibility(page);
        await page.screenshot({
          path: `shots/${info.project.name}-${theme}-${name}.png`,
          fullPage: true,
        });
      });
    }
  });
}

test("fits a screen 320 px wide, or 1280 px at 400% zoom", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 640 });
  for (const hash of Object.values(SCREENS)) {
    await open(page, hash);
    await page.waitForLoadState("networkidle");
    await checkNoSidewaysScroll(page);
  }
});

test("Vietnamese is drawn with the site's own fonts", async ({ page }) => {
  await open(page, "#/");
  const loaded = await page.evaluate(async () => {
    await document.fonts.ready;
    return [...document.fonts].filter((f) => f.status === "loaded").map((f) => f.family);
  });
  expect(new Set(loaded.map((f) => f.replaceAll('"', "")))).toEqual(
    new Set(["Newsreader", "Be Vietnam Pro"]),
  );
});
