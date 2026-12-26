import { test } from "./server";
import { expect } from "@playwright/test";
for (const width of [1366, 390])
  test(
    "course " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ page, server }) => {
      await page.setViewportSize({ width, height: 844 });
      await page.goto(server.url + "/learn/pulse");
      const audio = page.locator("audio");
      await audio.evaluate(async (e: HTMLAudioElement) => {
        await e.play();
        e.pause();
      });
      await page.locator(".choice").first().click();
      await expect(page.getByText(/Lịch ôn/)).toBeVisible();
      await page.getByLabel("Tôi đã học phần lý thuyết").check();
      await page.getByLabel("Ghi chú và tài liệu").fill("Mở lại đúng bài");
      await page.getByText("Lưu tiến độ").click();
      await expect(page.getByText("Đã lưu tiến độ")).toBeVisible();
      await page.goto(server.url + "/today");
      await page.locator('a[href="/learn/pulse"]').click();
      await expect(page.getByLabel("Ghi chú và tài liệu")).toHaveValue(
        "Mở lại đúng bài",
      );
      expect(await page.locator("input:checked").count()).toBe(1);
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth),
      ).toBeLessThanOrEqual(width);
      await page.screenshot({
        path: "../.local-grading/course-" + width + ".png",
        fullPage: true,
      });
    },
  );
