import { test } from "./server";
import { expect } from "@playwright/test";
for (const width of [1366, 390])
  test(
    "safe snapshot " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ page, server }) => {
      await page.setViewportSize({ width, height: 844 });
      await page.goto(server.url + "/practice/clap");
      await page.getByLabel("Sang trái").click();
      await page.getByText("Kiểm tra bài").click();
      await expect(page.getByText(/Đạt mục tiêu/)).toBeVisible();
      await page.getByText(/Hồ sơ/).click();
      const event = page.waitForEvent("download");
      await page.getByText("Tải bản sao").click();
      const file = await (await event).path();
      await page.getByLabel("Kiểm tra bản sao").setInputFiles(file);
      await expect(page.getByText("XP", { exact: true })).toBeVisible();
      await page.getByText("Xác nhận tạo bản phục hồi riêng").click();
      await expect(page.getByText("Đã tạo thư viện riêng.")).toBeVisible();
      await expect(page.locator("code")).toContainText(/--copy [0-9a-f]{32}/);
      await page.getByLabel("Kiểm tra bản sao").setInputFiles({
        name: "bad.sqlite3",
        mimeType: "application/vnd.sqlite3",
        buffer: Buffer.from("corrupt"),
      });
      await expect(page.getByText(/Không thể xử lý/)).toBeVisible();
      await page.goto(server.url + "/today");
      await expect(page.getByText(/10 XP/)).toBeVisible();
    },
  );
