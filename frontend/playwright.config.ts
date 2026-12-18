import { defineConfig } from "@playwright/test";
import { existsSync } from "node:fs";
const baseURL = "http://127.0.0.1:3197";
const api = "http://127.0.0.1:8197";
const chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
export default defineConfig({
  testDir: "e2e",
  timeout: 180000,
  workers: 1,
  use: {
    baseURL,
    launchOptions: existsSync(chrome) ? { executablePath: chrome } : {},
    reducedMotion: "reduce",
  },
  webServer: [
    {
      command:
        "cd .. && uv run --project backend uvicorn app.main:app --app-dir backend --port 8197",
      url: api + "/api/health",
      env: { LLM_PROVIDER: "mock", CORS_ORIGINS: baseURL, HF_HUB_OFFLINE: "1" },
      timeout: 120000,
    },
    {
      command: "npm run dev -- --hostname 127.0.0.1 --port 3197",
      url: baseURL,
      env: { NEXT_PUBLIC_API_URL: api },
      timeout: 120000,
    },
  ],
});
