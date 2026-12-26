import { test } from "./server";
import { expect } from "@playwright/test";
import { listen } from "./listen";
test(
  "mute, short loops, failed evidence and lost answer",
  { tag: "@pc" },
  async ({ page, server }) => {
    await page.goto(server.url + "/practice");
    const btn = (name: string) =>
      page.getByRole("button", { name, exact: true });
    const volume = page.getByLabel("Âm lượng", { exact: true });
    await volume.press("Home");
    await btn("Nghe A").click();
    await page.waitForFunction(
      () =>
        Number(
          document.querySelector<HTMLInputElement>('[aria-label="Tua"]')?.value,
        ) > 0.65,
    );
    await btn("Tạm dừng").click();
    await expect(page.locator(".listenHint")).toContainText("0/3");
    await page.getByLabel("Cuối (s)").fill("0.1");
    await page.getByLabel("Cuối (s)").press("Enter");
    await volume.press("End");
    await page.route("**/played", (route) => route.abort(), { times: 1 });
    await btn("Nghe lại X").click();
    await btn("Thử lại").click();
    await expect(btn("Nghe X")).toContainText("✓");
    await page.reload();
    await expect(btn("Nghe X")).toContainText("✓");
    await listen(page);
    await page.route(
      "**/daily/*",
      async (r) => {
        await r.fetch();
        await r.abort();
      },
      { times: 1 },
    );
    await btn("X giống B").click();
    await expect(page.getByRole("alert")).toContainText("Chưa lưu");
    await btn("X giống B").click();
    await expect(page.locator(".master p")).toContainText("/1 lượt đúng");
    await expect(page.locator(".quests")).toContainText("1/3");
    await btn("Lượt mới").click();
    await expect(page.locator(".listenHint")).toContainText("0/3");
    await btn("Xem lời giải").click();
    await expect(page.locator(".answers b")).toContainText("Tự học");
    await expect(page.locator(".quests")).toContainText("1/3");
  },
);
