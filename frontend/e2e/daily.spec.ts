import { listen } from "./listen";
import { test } from "./server";
import { expect } from "@playwright/test";
for (const [width, height] of [
  [1344, 756],
  [1366, 768],
  [390, 844],
  [1440, 900],
  [1024, 768],
  [768, 1024],
  [720, 450],
]) {
  test(
    "daily " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ page, server }) => {
      await page.setViewportSize({ width, height });
      await page.goto(server.url + "/practice");
      const btn = (name: string) =>
        page.getByRole("button", { name, exact: true });
      await expect(btn("Nghe X")).toBeVisible();
      await page.evaluate(() => document.fonts.ready);
      await page.screenshot({
        path: "../.local-grading/daily-" + width + ".png",
      });
      expect(
        await page.evaluate(() => document.body.scrollWidth),
      ).toBeLessThanOrEqual(width);
      expect(await page.locator(".daily section").count()).toBe(6);
      if (width >= 1280)
        console.log(
          width,
          await page
            .locator(".daily section")
            .evaluateAll((xs) =>
              xs.map((x) => Math.round(x.getBoundingClientRect().bottom)),
            ),
        );
      await expect(page.getByLabel("Hz", { exact: true })).toBeDisabled();
      if (width >= 1280) {
        for (const panel of await page.locator(".daily section").all())
          await expect(panel).toBeInViewport({ ratio: 1 });
      }
      await page.getByLabel("Đầu (s)").fill("0.5");
      await page.getByLabel("Đầu (s)").press("Enter");
      await page.getByLabel("Cuối (s)").fill("2.5");
      await page.getByLabel("Cuối (s)").press("Enter");
      await page.getByLabel("Tốc độ phát").selectOption("0.75");
      await btn("Tiến nửa giây").click();
      await expect(page.getByLabel("Tua", { exact: true })).toHaveValue("1");
      await expect(page.getByLabel("Tua", { exact: true })).toHaveCSS(
        "--played",
        "25%",
      );
      if (width === 1366) {
        await page.screenshot({ path: "../.local-grading/glow-seek-1366.png" });
      }
      await btn("Lùi nửa giây").click();
      await expect(page.getByLabel("Tua", { exact: true })).toHaveValue("0.5");
      await btn("Nghe A").click();
      await page.waitForFunction(
        () =>
          Number(
            document.querySelector<HTMLInputElement>('[aria-label="Tua"]')
              ?.value,
          ) > 0.7,
      );
      await btn("Nghe B").click();
      await btn("Nghe X").click();
      expect(
        Number(await page.getByLabel("Tua", { exact: true }).inputValue()),
      ).toBeGreaterThan(0.68);
      await page.screenshot({
        path: "../.local-grading/playing-" + width + ".png",
      });
      await page.locator(".pads button").first().click();
      await expect(btn("Nghe X")).toHaveAttribute("aria-pressed", "false");
      await btn("Phát nhịp").click();
      await btn("Dừng nhịp").click();
      await listen(page);
      await btn("X giống A").click();
      await expect(btn("Lượt mới")).toBeVisible();
      const msg = await page.locator(".answers b").innerText();
      await page.screenshot({
        path:
          "../.local-grading/" +
          (msg.includes("Chính") ? "correct" : "wrong") +
          "-" +
          width +
          ".png",
      });
      await page.reload();
      await expect(page.locator(".answers b")).toHaveText(msg);
      const gain = page.getByLabel("dB", { exact: true });
      await expect(gain).toHaveValue("-6");
      await gain.fill("-3");
      await gain.press("Enter");
      await btn("Hoàn tác").click();
      await expect(gain).toHaveValue("-6");
      await btn("Nghe EQ").click();
      await btn("Bypass").click();
      await btn("Lượt mới").click();
      await btn("Xem lời giải").click();
      await expect(page.locator(".answers b")).toContainText("Tự học");
    },
  );
}
