import { test } from "./server";
import { expect } from "@playwright/test";
import { compareCoach } from "./coach-flow";
import { listen } from "./listen";
for (const [width, height] of [
  [1366, 768],
  [1920, 1080],
])
  test(
    "complete PC session " + width,
    { tag: "@pc" },
    async ({ page, server }) => {
      const errors: string[] = [];
      page.on("pageerror", (e) => errors.push(e.message));
      page.on("console", (message) => {
        if (message.type() === "error") errors.push(message.text());
      });
      await page.setViewportSize({ width, height });
      await page.goto(server.url + "/today");
      await page.locator(".hero .cta").click();
      await page.getByRole("button", { name: "Nghe mẫu", exact: true }).click();
      await page.getByLabel("Sang trái").click();
      await expect(page.getByText("Đã lưu nháp")).toBeVisible();
      await page.getByText("Kiểm tra bài", { exact: true }).click();
      await expect(page.getByText(/Đạt mục tiêu/).first()).toBeVisible();
      await page.locator("nav a[href='/practice']").click();
      await expect(page.locator(".quests")).toContainText("1/1");
      for (let i = 1; i <= 3; i++) {
        await expect(
          page.getByText("X giống A", { exact: true }),
        ).toBeDisabled();
        await listen(page);
        await page.getByText("X giống A", { exact: true }).click();
        await expect(page.locator(".quests")).toContainText(i + "/3");
        if (i < 3) await page.getByText("Lượt mới", { exact: true }).click();
      }
      await page.reload();
      await expect(page.locator(".quests")).toContainText("3/3");
      await expect(page.locator(".master p")).toContainText("/3 lượt đúng");
      await page.screenshot({
        path:
          "../.local-grading/pc-2.1.1-2.2/" +
          process.env.PC_STAGE +
          "-complete-" +
          width +
          ".png",
      });
      const accuracy = await page.locator(".master p").innerText();
      await page.locator("nav a[href='/progress']").click();
      await expect(page.locator(".progressCards")).toContainText(accuracy);
      await expect(page.locator(".progressCards")).toContainText("4/4 bước");
      await page.screenshot({
        path:
          "../.local-grading/pc-2.1.1-2.2/" +
          process.env.PC_STAGE +
          "-progress-" +
          width +
          ".png",
      });
      await page.reload();
      await expect(page.locator("header")).toContainText("10 XP");
      await page.locator("nav a[href='/studio']").click();
      await page.getByText("AI Coach · Phân tích bài của tôi").click();
      await compareCoach(page);
      await page.reload();
      await expect(page.locator(".mixCoach")).toContainText("Hỏi kiến thức");
      await expect(page.locator(".mixCoach article")).toHaveCount(0);
      expect(errors).toEqual([]);
    },
  );
