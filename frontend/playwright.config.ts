import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { defineConfig, devices } from "@playwright/test";

const port = 8123;
const python = process.env.SBO_PYTHON ?? "../backend/.venv/bin/python";

/** The real server with a real, new SQLite file. Nothing between the browser and it is mocked. */
export default defineConfig({
  testDir: "e2e",
  workers: 1, // one database, as one person at one computer would have
  retries: 0,
  timeout: 45_000,
  forbidOnly: Boolean(process.env.CI),
  reporter: [["list"], ["html", { open: "never" }]],
  use: { baseURL: `http://127.0.0.1:${port}`, locale: "vi-VN", trace: "retain-on-failure" },
  projects: [
    { name: "mobile", use: { ...devices["Pixel 7"], viewport: { width: 390, height: 844 } } },
    { name: "desktop", use: { ...devices["Desktop Chrome"] } },
  ],
  webServer: {
    command: `${python} -m smart_buffet serve`,
    url: `http://127.0.0.1:${port}/api/v1/health`,
    env: {
      SMART_BUFFET_PORT: String(port),
      SMART_BUFFET_DB: join(mkdtempSync(join(tmpdir(), "sbo-e2e-")), "e2e.sqlite3"),
    },
  },
});
