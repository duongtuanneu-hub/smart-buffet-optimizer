import AxeBuilder from "@axe-core/playwright";
import { test as base, expect, type Page } from "@playwright/test";

/** Every test also fails on a console error, a page error or a request to another site. */
export const test = base.extend<{ page: Page }>({
  page: async ({ page, baseURL }, run) => {
    const troubles: string[] = [];
    page.on("pageerror", (error) => troubles.push(error.message));
    page.on("console", (message) => {
      if (message.type() === "error") troubles.push(message.text());
    });
    page.on("request", (request) => {
      const url = request.url();
      if (!url.startsWith(baseURL ?? "") && !url.startsWith("data:")) troubles.push(`left: ${url}`);
    });
    await run(page);
    // The browser reports every 4xx itself. Tests that expect one check what the screen says.
    expect(troubles.filter((t) => !t.includes("Failed to load resource"))).toEqual([]);
  },
});
export { expect };

export const SAMPLE = "#/nha-hang/mau/ve/premium";

/** Results need a confirmed profile, so they are reached through it, as a person would. */
export async function open(page: Page, hash: string) {
  if (/\/(ket-qua|thu-thay-doi|so-sanh)$/.test(hash)) {
    await page.goto(`/${hash.replace(/[^/]+$/, "ho-so")}`);
    await page.getByRole("button", { name: "Xem kết quả" }).click();
    await expect(page).toHaveURL(/ket-qua$/);
  }
  await page.goto(`/${hash}`);
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
}

export async function checkAccessibility(page: Page) {
  // Colours in the middle of a fade are nobody's design.
  await page.waitForFunction(() => document.getAnimations().every((a) => a.playState !== "running"));
  const result = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"])
    .analyze();
  expect(
    result.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(" | ")}`),
  ).toEqual([]);
}

export async function checkNoSidewaysScroll(page: Page) {
  const extra = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(extra).toBeLessThanOrEqual(0);
}
