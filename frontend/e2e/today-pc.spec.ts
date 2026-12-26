import { capturePrefix } from "./capture-path";
import { expect } from "@playwright/test";
import { test } from "./server";
test(
  "home keyboard resume, failed attempt and review",
  { tag: "@pc" },
  async ({ page, server }) => {
    await page.setViewportSize({ width: 1366, height: 768 });
    const home = page.locator('nav a[href="/today"]');
    const launch = page.locator(".hero .cta");
    const snap = async (name: string) =>
      page.screenshot({
        path:
          capturePrefix("pc-2.1.1-2.2") +
          "-" +
          name +
          ".png",
      });
    await page.goto(server.url + "/today");
    await expect(launch).toContainText("Bắt đầu");
    await expect(page.locator(".plan")).toContainText("0 phút");
    await launch.focus();
    await page.keyboard.press("Tab");
    await page.keyboard.press("Shift+Tab");
    await expect(launch).toBeFocused();
    await page.keyboard.press("Enter");
    await page.getByRole("button", { name: "Nghe mẫu" }).press("Space");
    await page.getByLabel("Sang phải").click();
    await expect(page.getByText("Đã lưu nháp")).toBeVisible();
    await home.click();
    await page.reload();
    await expect(launch).toContainText("Học tiếp");
    await snap("draft");
    await launch.click();
    await page.getByText("Kiểm tra bài").click();
    await expect(page.getByText("Cần thử lại")).toBeVisible();
    await home.click();
    await expect(page.locator(".recap")).toContainText("ô 13");
    await snap("failed");
    await launch.click();
    await page.getByText("Sửa và nghe lại").click();
    await page.getByLabel("Clap bước 13", { exact: true }).click();
    await expect(page.getByText("Đã lưu nháp")).toBeVisible();
    await page.getByText("Kiểm tra bài").click();
    await expect(page.getByText(/Đạt mục tiêu/)).toBeVisible();
    await home.click();
    await page.reload();
    await expect(page.locator(".plan")).toContainText("1/1");
    await snap("passed");
    await page.route("**/api/v1/home", async (route) => {
      const response = await route.fetch({ maxRetries: 1 });
      const data = await response.json();
      // Review follows the three daily listening rounds.
      data.rewards.eq_today = 3;
      data.rewards.review_due = true;
      data.rewards.review = "2026-01-01";
      await route.fulfill({ response, json: data });
    });
    await page.reload();
    await expect(launch).toContainText("Ôn lại");
    await snap("due");
    await page.unrouteAll({ behavior: "wait" });
    await launch.click();
    await page.getByText("Làm lại bài clap").click();
    await expect(page.getByText(/Bước 14/)).toBeVisible();
  },
);
