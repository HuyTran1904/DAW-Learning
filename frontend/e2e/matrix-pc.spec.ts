import { capturePrefix } from "./capture-path";
import { test } from "./server";
import { expect } from "@playwright/test";
for (const [width, height] of [
  [1280, 640],
  [1280, 720],
  [1344, 756],
  [1366, 768],
  [1440, 900],
  [1536, 864],
  [1920, 1080],
])
  test(
    "PC viewport " + width + "x" + height,
    { tag: "@pc" },
    async ({ page, server, browser }) => {
      await page.setViewportSize({ width, height });
      await page.goto(server.url + "/practice");
      await page.locator(".daily").waitFor();
      await page.evaluate(() => document.fonts.ready);
      const panels = page.locator(".daily section");
      await expect(panels).toHaveCount(6);
      const metrics = await page.evaluate(() => ({
        viewport: [innerWidth, innerHeight],
        dpr: devicePixelRatio,
        scroll: document.documentElement.scrollWidth,
        boxes: Array.from(document.querySelectorAll(".daily section"), (s) => {
          const { left, top, right, bottom } = s.getBoundingClientRect();
          return { left, top, right, bottom };
        }),
      }));
      console.log(browser.version(), JSON.stringify(metrics));
      expect(metrics.viewport).toEqual([width, height]);
      expect(metrics.scroll).toBeLessThanOrEqual(width);
      await page.screenshot({
        path:
          capturePrefix("pc-2.1.1-2.2") +
          "-" +
          width +
          "x" +
          height +
          ".png",
      });
      for (const [i, a] of metrics.boxes.entries()) {
        if (i === 0 || height >= 720)
          expect(a.bottom).toBeLessThanOrEqual(height);
        for (const b of metrics.boxes.slice(i + 1))
          expect(
            a.left >= b.right ||
              a.top >= b.bottom ||
              a.right <= b.left ||
              a.bottom <= b.top,
          ).toBeTruthy();
      }
      await expect(page.locator(".listenHint")).toBeInViewport({ ratio: 1 });
      await expect(page.locator(".answers")).toBeInViewport({ ratio: 1 });
      await page.getByRole("button", { name: "Nghe B", exact: true }).click();
      await expect(
        page.getByRole("button", { name: "Nghe B", exact: true }),
      ).toHaveAttribute("aria-pressed", "true");
      await page.getByRole("button", { name: "Tạm dừng" }).click();
    },
  );

test(
  "computed PC contrast and keyboard focus",
  { tag: "@pc" },
  async ({ page, server }) => {
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/practice");
    await page.locator(".listenHint").waitFor();
    const ratios = await page.evaluate(() => {
      const luminance = (rgb: string) =>
        rgb
          .match(/\d+/g)!
          .slice(0, 3)
          .reduce((sum, x, i) => {
            const v = Number(x) / 255;
            return (
              sum +
              [0.2126, 0.7152, 0.0722][i] *
                (v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4))
            );
          }, 0.05);
      const contrast = (a: string, b: string) =>
        Math.max(luminance(a) / luminance(b), luminance(b) / luminance(a));
      return [
        ".listenHint",
        ".daily .transport .cta",
        ".daily .master p",
        ".daily .pads button",
        ".daily .eq small",
        ".daily .limits input",
      ].map((selector) => {
        const el = document.querySelector(selector)!;
        const style = getComputedStyle(el);
        let node = el;
        while (getComputedStyle(node).backgroundColor === "rgba(0, 0, 0, 0)")
          node = node.parentElement!;
        const bg = getComputedStyle(node).backgroundColor;
        return {
          selector,
          ratio: contrast(style.color, bg),
          border: contrast(style.borderColor, bg),
        };
      });
    });
    console.log(JSON.stringify(ratios));
    for (const item of ratios)
      expect(item.ratio, item.selector).toBeGreaterThanOrEqual(4.5);
    expect(ratios.at(-1)!.border).toBeGreaterThanOrEqual(3);
    await page.keyboard.press("Tab");
    await expect(page.locator(":focus-visible")).toHaveCount(1);
  },
);
