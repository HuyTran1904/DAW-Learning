import { listen } from "./listen";
import { test } from "./server";
import { expect } from "@playwright/test";

test(
  "daily controls, pad PCM, EQ dragging and enlarged layout",
  { tag: "@pc" },
  async ({ page, server }) => {
    await page.addInitScript(() => {
      const start = AudioBufferSourceNode.prototype.start;
      AudioBufferSourceNode.prototype.start = function (...args) {
        const data = this.buffer?.getChannelData(0);
        if (data && this.buffer!.duration < 1) {
          const set = new Set(JSON.parse(document.body.dataset.tones || "[]"));
          set.add(data.slice(1, 25).join(","));
          document.body.dataset.tones = JSON.stringify([...set]);
        }
        return start.apply(this, args);
      };
    });
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(server.url + "/practice");
    const btn = (name: string) =>
      page.getByRole("button", { name, exact: true });
    await expect(btn("Nghe X")).toBeVisible();
    await page.keyboard.type("asdfghjklzxc");
    expect(
      await page.evaluate(
        () => JSON.parse(document.body.dataset.tones || "[]").length,
      ),
    ).toBe(12);
    await btn("Tap Tempo").click();
    await page.waitForTimeout(375);
    await btn("Tap Tempo").click();
    expect(
      Number(await page.getByLabel("Tempo", { exact: true }).inputValue()),
    ).toBeGreaterThan(100);
    await page.getByLabel(/Swing/).press("ArrowRight");
    await expect(page.getByText("Swing 1%")).toBeVisible();
    await btn("Xem lời giải").click();
    await expect(btn("Nghe EQ")).toBeVisible();
    const box = await page.locator(".eq>svg").boundingBox();
    if (!box) throw Error("Missing plot");
    await page.mouse.move(box.x + box.width * 0.8, box.y + box.height * 0.75);
    await page.mouse.down();
    await page.mouse.move(box.x + box.width * 0.5, box.y + box.height * 0.25, {
      steps: 8,
    });
    await page.mouse.up();
    await expect(page.getByLabel("dB", { exact: true })).toHaveValue("6");
    await btn("Đặt lại").click();
    await expect(page.getByLabel("Hz", { exact: true })).toHaveValue("2500");
    const run = test.info().repeatEachIndex;
    await page.screenshot({
      path: "../.local-grading/eq-explore" + (run ? "-" + run : "") + ".png",
    });
  },
);
test(
  "compact EQ after exploration",
  { tag: "@compact" },
  async ({ page, server }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(server.url + "/practice");
    await page.getByText("Xem lời giải", { exact: true }).click();
    await expect(page.getByText("Nghe EQ", { exact: true })).toBeVisible();
    await page.setViewportSize({ width: 720, height: 450 });
    await page.screenshot({
      path: "../.local-grading/eq-compact.png",
      fullPage: true,
    });
    expect(
      await page.evaluate(() => document.body.scrollWidth),
    ).toBeLessThanOrEqual(720);
  },
);

test(
  "two tabs keep the first saved EQ answer",
  { tag: "@pc" },
  async ({ page, server, context }) => {
    await page.goto(server.url + "/practice");
    await expect(page.getByText("X giống A", { exact: true })).toBeVisible();
    const id = await page.evaluate(() => sessionStorage.getItem("dailyEQ")!);
    const second = await context.newPage();
    await second.addInitScript(
      (value) => sessionStorage.setItem("dailyEQ", value),
      id,
    );
    await second.goto(server.url + "/practice");
    await expect(second.getByText("X giống B", { exact: true })).toBeVisible();
    await listen(second);
    await listen(page);
    await page.getByText("X giống A", { exact: true }).click();
    await expect(page.getByText("Lượt mới", { exact: true })).toBeVisible();
    await second.getByText("X giống B", { exact: true }).click();
    await expect(second.locator(".answers b")).toHaveText(
      await page.locator(".answers b").innerText(),
    );
    await expect(second.locator(".master p")).toHaveText(/^[01]\/1 lượt đúng$/);
  },
);
