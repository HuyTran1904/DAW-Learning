import { test } from "./server";
import { expect } from "@playwright/test";
for (const width of [1366, 390])
  test(
    "study calendar " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ page, server }) => {
      await page.setViewportSize({ width, height: 844 });
      await page.goto(server.url + "/progress/calendar");
      await page.getByText("Nhật ký ngày").click();
      await page.getByLabel("Tổng phút đã học").fill("30");
      await page.getByLabel("Ghi chú ngày").fill("Nghe lại nhịp");
      await page.getByText("Lưu nhật ký").click();
      await expect(page.getByText(/Tuần này · 30/)).toBeVisible();
      await page.getByText("Quỹ thời gian và mục tiêu").click();
      await page.getByLabel("Mục tiêu tuần").fill("Chơi chậm");
      await page.getByText("Lưu kế hoạch").click();
      await expect(
        page.getByText("Chơi chậm", { exact: true }).first(),
      ).toBeVisible();
      await page.getByText("Chỉ tiêu tuần").click();
      await page.getByLabel("Phút Production").fill("90");
      await page.getByText("Lưu chỉ tiêu").click();
      await expect(page.getByText(/30\/90/)).toBeVisible();
      await page.reload();
      await expect(page.getByText(/30\/90/)).toBeVisible();
      await page.getByText("Nhật ký ngày").click();
      await expect(page.getByLabel("Ghi chú ngày")).toHaveValue(
        "Nghe lại nhịp",
      );
      const event = page.waitForEvent("download");
      await page.getByText("Tải tổng kết 8 tuần").click();
      expect((await event).suggestedFilename()).toBe("weeks.csv");
      await page.screenshot({
        path: "../.local-grading/calendar-" + width + ".png",
      });
    },
  );
