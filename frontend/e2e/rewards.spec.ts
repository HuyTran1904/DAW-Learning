import { test } from "./server";
import { expect } from "@playwright/test";
for (const width of [1366, 390])
  test(
    "earned rewards " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ server, page }) => {
      await page.setViewportSize({ width, height: 844 });
      await page.goto(server.url + "/practice/clap");
      await page.getByLabel("Sang phải").click();
      await page.getByText("Kiểm tra bài").click();
      await expect(page.getByText("Đã luyện · +5 XP")).toBeVisible();
      await page.getByLabel("Clap bước 13", { exact: true }).click();
      await page.getByText("Kiểm tra bài").click();
      await expect(page.getByText("Đã luyện · +5 XP")).toBeVisible();
      await page.locator("nav").getByText("Tiến độ").click();
      await expect(page.getByText("10 XP · Chuỗi 1 ngày")).toBeVisible();
      await page.reload();
      await expect(page.getByText("✓ Đã đạt · Sửa đúng clap")).toBeVisible();
      await page.screenshot({
        path: "../.local-grading/rewards-" + width + ".png",
        fullPage: true,
      });
    },
  );
