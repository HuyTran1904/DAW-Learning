import { chromium, expect } from "@playwright/test";
import { test } from "./server";
import { mkdir, writeFile } from "node:fs/promises";
import { join } from "node:path";
for (const percent of [100, 125, 150, 200])
  test(
    "Edge desktop zoom " + percent,
    { tag: "@pc" },
    async ({ server }, info) => {
      const profile = info.outputPath("zoom-profile");
      await mkdir(join(profile, "Default"), { recursive: true });
      const level = Math.log(percent / 100) / Math.log(1.2);
      await writeFile(
        join(profile, "Default", "Preferences"),
        JSON.stringify({ partition: { default_zoom_level: { x: level } } }),
      );
      const context = await chromium.launchPersistentContext(profile, {
        channel: "msedge",
        headless: true,
        viewport: null,
        args: ["--disable-gpu", "--window-size=1920,1080"],
      });
      try {
        const page = context.pages()[0];
        for (const tab of [
          "today",
          "practice",
          "learn",
          "studio",
          "studio/sound",
          "progress",
          "learn/self/Z01.08",
          "learn/self/A01.10",
        ]) {
          await page.goto(server.url + "/" + tab);
          await page
            .locator(
              tab === "practice"
                ? ".daily"
                : tab === "studio"
                  ? ".room"
                  : "main h1",
            )
            .first()
            .waitFor();
          await page.evaluate(() => document.fonts.ready);
          const result = await page.evaluate(() => ({
            width: innerWidth,
            height: innerHeight,
            dpr: devicePixelRatio,
            outer: outerWidth,
            scroll: document.documentElement.scrollWidth,
          }));
          console.log(tab, JSON.stringify(result));
          expect(result.dpr).toBeCloseTo(percent / 100, 2);
          expect(result.scroll).toBeLessThanOrEqual(result.width);
          if (tab.startsWith("learn/self")) {
            if (percent===200) await page.locator(".brief").scrollIntoViewIfNeeded();
            await expect(page.locator(".brief")).toBeInViewport();
            if (percent===200) await page.getByRole("button", {name:"Mở sổ trên máy"}).scrollIntoViewIfNeeded();
            await expect(
              page.getByRole("button", { name: "Mở sổ trên máy" }),
            ).toBeInViewport({ ratio: 1 });
            const cdp = await context.newCDPSession(page);
            const shot = await cdp.send("Page.captureScreenshot", {
              format: "png",
              fromSurface: true,
            });
            await writeFile(
              info.outputPath(
                "self-" + percent + "-" + tab.split("/").at(-1) + ".png",
              ),
              Buffer.from(shot.data, "base64"),
            );
            await cdp.detach();
          }
          if (tab === "practice") {
            // At 200% the two panels stack in a 494 CSS-pixel viewport.
            if (percent===200) await page.locator(".coach").scrollIntoViewIfNeeded();
            await expect(page.locator(".coach")).toBeInViewport({ ratio: 1 });
            if (percent===200) await page.getByRole("button", {name:"Nghe lại X"}).scrollIntoViewIfNeeded();
            await expect(
              page.getByRole("button", { name: "Nghe lại X" }),
            ).toBeInViewport({ ratio: 1 });
            // Capture the whole browser surface. Playwright's CSS clip can truncate a zoomed viewport.
            const cdp = await context.newCDPSession(page);
            const shot = await cdp.send("Page.captureScreenshot", {
              format: "png",
              fromSurface: true,
            });
            await writeFile(
              "../.local-grading/pc-2.1.1-2.2/zoom-" + percent + ".png",
              Buffer.from(shot.data, "base64"),
            );
            await cdp.detach();
            await page
              .getByRole("button", { name: "Nghe X", exact: true })
              .click();
            await expect(page.locator(".listenHint")).toContainText("1/3");
            await page.keyboard.press("Escape");
            await page.locator(".pads button").last().click();
          }
        }
      } finally {
        await context.close();
      }
    },
  );
