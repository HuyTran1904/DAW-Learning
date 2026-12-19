import { test } from "./server";
import { expect } from "@playwright/test";
for (const width of [1366, 390])
  test(
    "blind comparison " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ server, page }) => {
      await page.setViewportSize({ width, height: 844 });
      await page.goto(server.url + "/studio/compare");
      for (const [i, id] of ["pulse", "signal_flow"].entries()) {
        const response = await page.request.get(
          server.url + "/api/v1/lessons/" + id + "/audio",
        );
        await page
          .locator("input[type=file]")
          .nth(i)
          .setInputFiles({
            name: id + ".wav",
            mimeType: "audio/wav",
            buffer: await response.body(),
          });
      }
      await page.getByText("Chuẩn bị nghe").click();
      for (let i = 1; i <= 8; i++) {
        await expect(page.getByText("Lượt " + i + " / 8")).toBeVisible();
        await expect(page.locator("body")).not.toContainText("pulse.wav");
        for (const s of ["A", "B", "X"]) {
          const el = page.getByRole("button", {
            name: "Nghe " + s,
            exact: true,
          });
          await el.click();
          await expect(el).toHaveAttribute("aria-pressed", "true");
        }
        await page.getByText("X là A").click();
      }
      await expect(page.getByText("Đã lưu phiên nghe")).toBeVisible();
      const event = page.waitForEvent("download");
      await page.getByText("Xuất CSV").click();
      const path = await (await event).path();
      await page.reload();
      await page.getByLabel("Nhập CSV ABX").setInputFiles(path);
      await expect(page.getByText("Phiên đã có trong lịch sử")).toBeVisible();
      await expect(page.getByText("Xuất CSV")).toHaveCount(1);
    },
  );
