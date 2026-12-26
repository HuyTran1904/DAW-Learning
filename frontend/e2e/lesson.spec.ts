import { expect } from "@playwright/test";
import { test } from "./server";
for (const [width, height] of [
  [1440, 900],
  [1366, 768],
  [768, 1024],
  [390, 844],
  [720, 450],
]) {
  test(
    "clap " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ browser, server }) => {
      const page = await browser.newPage({
        viewport: { width, height },
        hasTouch: width === 390,
        reducedMotion: "reduce",
        deviceScaleFactor: width === 720 ? 2 : 1,
        baseURL: server.url,
      });
      await page.goto("/today");
      const press = async (text: string) => {
        const el = page.getByText(text, { exact: true }).first();
        await expect(el).toBeEnabled();
        if (width === 390) await el.tap();
        else {
          await el.focus();
          await expect(el).toBeFocused();
          await el.press("Enter");
        }
      };
      await expect(page.getByText("Bắt đầu học")).toBeVisible();
      await page.evaluate(() => document.fonts.ready);
      await page.screenshot({
        path: "../.local-grading/today-" + width + ".png",
      });
      await press("Bắt đầu học");
      const button = page.getByRole("button", { name: "Nghe mẫu" });
      await expect(button).toBeInViewport({ ratio: 1 });
      console.log(width, await button.boundingBox());
      await press("Nghe mẫu");
      await expect(button).toHaveAttribute("aria-pressed", "true");
      await page.screenshot({
        path: "../.local-grading/clap-" + width + ".png",
      });
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth),
      ).toBeLessThanOrEqual(width);
      if (width === 390) {
        const grid = page.locator(".scroll");
        await expect
          .poll(() => grid.evaluate((el) => el.scrollLeft))
          .toBeGreaterThan(0);
        for (const label of ["Kick", "Clap"])
          await expect(
            page.locator(".trackNames").getByText(label, { exact: true }),
          ).toBeInViewport({
            ratio: 1,
          });
        await page.screenshot({ path: "../.local-grading/lanes-390.png" });
      }
      await press("Kiểm tra bài");
      await expect(page.getByText(/trễ 150 ms/)).toBeVisible();
      await page.reload();
      await expect(page.getByText(/trễ 150 ms/)).toBeVisible();
      await press("Sửa và nghe lại");
      await expect(
        page.getByRole("button", { name: "Sang trái" }),
      ).toBeEnabled();
      await page.getByRole("button", { name: "Sang trái" }).press("Enter");
      await expect(page.getByText(/Clap 2 · Bước 13/)).toBeVisible();
      await expect(page.getByText("Đã lưu nháp")).toBeVisible();
      await press("Bản của tôi");
      await press("Kiểm tra bài");
      await expect(page.getByText(/Đạt mục tiêu/)).toBeVisible();
      await expect(page.getByText(/150 ms → 0 ms/)).toBeVisible();
      if (width === 390) await server.restart();
      await page.reload();
      await expect(page.getByText(/Đạt mục tiêu/)).toBeVisible();
      await page.getByText("Học bài tiếp theo").click();
      await expect(page.locator("a.cta[href='/practice/clap']")).toHaveCount(0);
      await page.locator("nav").getByText("Hôm nay").click();
      await page.reload();
      await expect(page.locator(".hero a.cta")).toBeVisible();
      await expect(page.locator(".hero a.cta")).not.toHaveAttribute(
        "href",
        "/practice/clap",
      );
      await page.close();
    },
  );
}
