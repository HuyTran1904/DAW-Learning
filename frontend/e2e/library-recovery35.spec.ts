import { expect } from "@playwright/test";
import { test } from "./server";

test("PC handles one reset while loading the library and keeps manual recovery", { tag: "@pc" },
  async ({ page, server }) => {
    let reads = 0;
    let reset = true;
    await page.route("**/api/v1/home", async (route) => {
      if (route.request().method() !== "GET") throw Error("Unexpected write");
      reads++;
      if (reset || reads === 1) return route.abort("connectionreset");
      return route.continue();
    });
    await page.goto(server.url + "/practice");
    const retry = page.getByRole("button", { name: /Không mở được thư viện/ });
    await expect(retry).toBeVisible();
    expect(reads).toBe(2);
    reset = false;
    await retry.click();
    const play = page.getByRole("button", { name: "Nghe X", exact: true });
    await expect(play).toBeVisible();
    reads = 0;
    await page.reload();
    await expect(play).toBeVisible();
    expect(reads).toBe(2);
    await page.unroute("**/api/v1/home");
    let rejected = 0;
    await page.route("**/api/v1/home", async (route) => {
      rejected++;
      await route.fulfill({ status: 403 });
    });
    await page.reload();
    await expect(retry).toBeVisible();
    expect(rejected).toBe(1);
  },
);
