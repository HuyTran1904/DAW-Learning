import { test } from "./server";
import { expect } from "@playwright/test";

for (const width of [390, 1366])
  test(
    "first session " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ page, server }) => {
      await page.setViewportSize({ width, height: 844 });
      await page.goto(server.url + "/learn");
      await page.getByRole("link", { name: /Buổi học đầu tiên/ }).click();
      const check = page.getByLabel("1. Mở FL Studio");
      await expect(check).toBeVisible();
      expect(
        await page.evaluate(() => document.body.scrollWidth),
      ).toBeLessThanOrEqual(width);
      const audio = page.locator("audio");
      for (const player of [audio.first(), audio.last()])
        await expect(player).toHaveJSProperty("duration", 4);
      await page.screenshot({
        path: "../.local-grading/starter-" + width + ".png",
      });
      for (const player of [audio.first(), audio.last()])
        await player.evaluate((a: HTMLAudioElement) => a.play());
      await expect(audio.first()).toHaveJSProperty("paused", true);
      await page.getByText("Hồ sơ và mục tiêu").click();
      await page.getByLabel("Mục tiêu tuần này").fill("bass 808");
      await check.check();
      await page.getByLabel("Mốc nghe").fill("Ô 1, bản B");
      await page.getByRole("button", { name: "Lưu buổi học" }).click();
      await expect(page.getByText("Đã lưu buổi học trên máy")).toBeVisible();
      await page.reload();
      await expect(check).toBeChecked();
      await expect(page.getByLabel("Mốc nghe")).toHaveValue("Ô 1, bản B");
    },
  );
