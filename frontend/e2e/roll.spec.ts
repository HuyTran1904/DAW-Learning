import { test } from "./server";
import { expect } from "@playwright/test";
for (const width of [1366, 390])
  test(
    "Piano Roll " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ page, server }) => {
      await page.setViewportSize({ width, height: 844 });
      for (const kind of ["triad", "bass"]) {
        await page.goto(server.url + "/practice/" + kind);
        await page.getByText("▶ Nghe mẫu").click();
        if (kind === "triad") {
          for (const p of [64, 67]) {
            const lane = page.getByLabel("Thêm MIDI " + p, { exact: true });
            await expect(lane).toBeEnabled();
            await lane.press("Enter");
            await expect(page.getByLabel("Nốt " + p + " tick 0")).toBeVisible();
          }
        } else {
          const length = page.getByLabel("Độ dài", { exact: true });
          await length.fill("2400");
          await length.press("Enter");
        }
        await expect(page.getByText("Đã lưu nháp")).toBeVisible();
        await page.getByText("▶ Bản của tôi").click();
        await page.getByText("Kiểm tra bài").click();
        await expect(page.getByText("Đạt mục tiêu bài này")).toBeVisible();
        await page.reload();
        await expect(page.getByText("Đạt mục tiêu bài này")).toBeVisible();
        expect(
          await page.evaluate(() => document.documentElement.scrollWidth),
        ).toBeLessThanOrEqual(width);
        await page.screenshot({
          path: "../.local-grading/" + kind + "-" + width + ".png",
          fullPage: true,
        });
        await page.getByRole("button",{name:"MIDI",exact:true}).click();
        const download = page.waitForEvent("download");
        await page.getByText("Xuất MIDI").click();
        const file = await (await download).path();
        await page.locator("input[type=file]").setInputFiles(file);
        await expect(page.locator(".note")).toHaveCount(
          kind === "triad" ? 3 : 2,
        );
      }
    },
  );
