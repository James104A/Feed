import { createHash } from "node:crypto"
import { defineConfig, devices } from "@playwright/test"

// Each checkout (the main one and every factory cell) gets its own preview port, so tickets built in
// parallel never collide. E2E_PORT overrides it.
const port =
  Number(process.env.E2E_PORT) ||
  4200 + (parseInt(createHash("sha256").update(process.cwd()).digest("hex").slice(0, 8), 16) % 2000)

// Phone-first smoke tests against the built site (ADR-0004).
export default defineConfig({
  testDir: "e2e",
  reporter: "list",
  use: { baseURL: `http://127.0.0.1:${port}`, trace: "off" },
  projects: [{ name: "iphone", use: { ...devices["iPhone 13"], browserName: "chromium" } }],
  webServer: {
    command: `npx vite preview --port ${port} --strictPort --host 127.0.0.1`,
    url: `http://127.0.0.1:${port}`,
    reuseExistingServer: false,
    timeout: 60_000,
  },
})
