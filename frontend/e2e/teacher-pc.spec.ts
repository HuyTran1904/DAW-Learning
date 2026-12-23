import { capturePrefix } from "./capture-path";
import { expect } from "@playwright/test";
import { test } from "./server";
import { fixture } from "./coach-flow";
for (const width of [1366, 1440, 1536, 1920])
  test(
    "timestamp and B payload " + width,
    { tag: "@pc" },
    async ({ page, server }) => {
      test.setTimeout(65000);
      await page.setViewportSize({
        width,
        height:
          width === 1366
            ? 768
            : width === 1536
              ? 864
              : width === 1440
                ? 900
                : 1080,
      });
      await page.goto(server.url + "/studio/analyze");
      const a = fixture(true);
      await page.getByLabel("Chọn âm thanh").setInputFiles(a);
      const click = (s: string) => page.getByText(s, { exact: true }).click();
      const ask = async (q: string) => {
        await page.getByLabel("Câu hỏi cho Coach").fill(q);
        const pending = page.waitForResponse((r) =>
          r.url().includes("/mix-coach?"),
        );
        await click("Hỏi Coach");
        return await pending;
      };
      const point = await ask("Giây 1 có bị mất tiếng khi gộp mono không?");
      const { listen_window: w } = await point.json();
      expect.soft(w[0] <= 1 && w[1] > 1).toBeTruthy();
      await click("Đo lại bản B");
      await page.getByLabel("Chọn bản B").setInputFiles(fixture(false));
      await page.getByLabel("Tôi đã căn cùng mốc").check();
      await click("Đo lại bản B");
      const r = await ask("Mono tại 4,2s");
      expect
        .soft(Number(await r.request().headerValue("content-length")))
        .toBe(a.buffer.length);
      await expect(page.locator(".mixCoach article")).toBeVisible();
      await page
        .locator(".mixCoach")
        .screenshot({
          path:
            capturePrefix("road33") + width + ".png",
        });
      await expect(page.locator(".mixCoach article")).not.toContainText("B · Mono");
      await click("Đo lại bản B");
      await expect(page.getByLabel("Tôi đã căn cùng mốc")).not.toBeChecked();
      await expect(page.getByRole("button",{name:"Đối chiếu tại mốc A"})).toBeDisabled();
      await page.getByLabel("Chọn bản B").setInputFiles(fixture(false));
      await page.getByRole("button",{name:/Bỏ B/}).click();
      await expect(page.getByLabel("Chọn bản B")).toHaveValue("");
      const p = await ask("cách thêm pattern 2");
      expect
        .soft(Number(await p.request().headerValue("content-length")))
        .toBe(0);
      await expect(page.locator(".mixCoach article")).toContainText("Pattern");
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBeTruthy();
    },
  );
