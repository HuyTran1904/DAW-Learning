import { test } from "./server";
import { expect } from "@playwright/test";
for (const width of [1366, 390])
  test(
    "practice " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ server, page }) => {
      await page.setViewportSize({ width, height: 844 });
      await page.goto(server.url + "/practice/ear");
      await page.locator("audio").evaluate(async (el: HTMLAudioElement) => {
        await el.play();
        el.pause();
      });
      await page.locator(".choice").first().click();
      await expect(page.getByText(/Bạn chọn/)).toBeVisible();
      await page.reload();
      await expect(page.getByText(/Bạn chọn/)).toBeVisible();
      await page.getByText("Câu tiếp theo").click();
      await expect(page.getByText(/CÂU 2/)).toBeVisible();
      await page.goto(server.url + "/learn/check");
      await page.locator(".choice").first().click();
      await expect(page.getByText("Đã lưu câu trả lời")).toBeVisible();
      await page.reload();
      await expect(page.getByText(/Đã trả lời 1\//)).toBeVisible();
      await page.goto(server.url + "/studio/stems");
      const files = await Promise.all(
        ["pulse", "signal_flow"].map(async (id) => ({
          name: id + ".wav",
          mimeType: "audio/wav",
          buffer: await (
            await page.request.get(
              server.url + "/api/v1/lessons/" + id + "/audio",
            )
          ).body(),
        })),
      );
      await page.locator("input[type=file]").setInputFiles(files);
      await page.getByText("Phân tích các bè").click();
      await expect(page.getByText("Đã đo các stem")).toBeVisible();
      await expect(page.locator("audio")).toHaveCount(2);
      await page.screenshot({
        path: "../.local-grading/stems-" + width + ".png",
      });
    },
  );
