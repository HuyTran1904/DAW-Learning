import { capturePrefix } from "./capture-path";
import { test } from "./server";
import { expect } from "@playwright/test";
for (const [width, height] of [
  [1366, 768],
  [1920, 1080],
])
  test(
    "clap quest " + width,
    { tag: "@pc" },
    async ({ server, page, browser }) => {
      await page.setViewportSize({ width, height });
      const capture = async (name: string) => {
        await page.evaluate(() => document.fonts.ready);
        console.log(
          browser.version(),
          page.viewportSize(),
          await page.evaluate(() => window.devicePixelRatio),
        );
        await page.screenshot({
          path:
            capturePrefix("pc-2.1.1-2.2") +
            "-" +
            name +
            "-" +
            width +
            ".png",
        });
      };
      await page.goto(server.url + "/today");
      await page.locator(".hero").waitFor();
      await capture("today");
      await page.locator('nav a[href="/practice"]').click();
      const quest = page.locator(".quests a[href='/practice/clap']");
      await expect(quest).toContainText("0/1");
      await capture("practice");
      await quest.click();
      await page.getByRole("button", { name: "Nghe mẫu", exact: true }).click();
      await expect(page.locator("main button.cta")).toHaveCSS(
        "background-color",
        "rgb(233, 177, 141)",
      );
      await capture("clap");
      await page.getByText("Kiểm tra bài", { exact: true }).click();
      await expect(page.getByText(/trễ 150 ms/).first()).toBeVisible();
      await page.getByText("Sửa và nghe lại", { exact: true }).click();
      await page.getByLabel("Sang trái").click();
      await expect(page.getByText("Đã lưu nháp")).toBeVisible();
      await page.getByText("Kiểm tra bài", { exact: true }).click();
      await expect(page.getByText(/150 ms → 0 ms/)).toBeVisible();
      await expect(page.locator("header")).toContainText("10 XP");
      await capture("result");
      await page.locator('nav a[href="/today"]').click();
      await expect(page.locator(".hero a.cta")).not.toHaveAttribute(
        "href",
        "/practice/clap",
      );
      await page.locator('nav a[href="/practice"]').click();
      await quest.waitFor();
      await capture("quest");
      await expect.soft(quest).toContainText("1/1", { timeout: 1100 });
      await page.reload();
      await expect(quest).toContainText("1/1", { timeout: 3500 });
      await expect(page.locator("header")).toContainText("10 XP");
    },
  );
