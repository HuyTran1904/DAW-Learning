import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "e2e",
  reporter: process.env.DAW_PC_TIMING ? [["list"],["./e2e/timing151.ts"]] : undefined,
  workers: 1,
  use: {
    channel: "msedge",
    headless: true,
    launchOptions: { args: ["--disable-gpu", "--enable-automation"] },
  },
});
