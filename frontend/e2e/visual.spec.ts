import { test } from "./server";
import { expect } from "@playwright/test";
for (const width of [1366, 390])
  test(
    "five tabs " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ page, server }) => {
      await page.setViewportSize({ width, height: width === 390 ? 844 : 768 });
      for (const tab of ["today", "learn", "practice", "studio", "progress"]) {
        await page.goto(server.url + "/" + tab);
        await expect(page.locator("nav a.active")).toHaveAttribute(
          "href",
          "/" + tab,
        );
        if (width === 1366) {
          await expect(page.locator(".practiceExtras")).toBeVisible();
          await expect(page.locator("header progress")).toBeVisible();
        }
        await page
          .locator(
            (
              {
                studio: ".room",
                practice: ".daily",
                learn: ".row",
                today: ".hero",
                progress: "section",
              } as Record<string, string>
            )[tab],
          )
          .first()
          .waitFor();
        if (tab === "today") {
          await expect(page.locator(".study10 a.action10")).toBeVisible();
          await expect(page.locator(".journey10")).toContainText("Tuần này");
        }
        await page.evaluate(() => document.fonts.ready);
        await page.screenshot({
          path:
            "../.local-grading/" +
            (process.env.DAW_CAPTURE || "glow") +
            "-" +
            tab +
            "-" +
            width +
            ".png",
        });
        expect
          .soft(
            await page.evaluate(() => document.documentElement.scrollWidth),
            tab,
          )
          .toBeLessThanOrEqual(width);
      }
    },
  );
