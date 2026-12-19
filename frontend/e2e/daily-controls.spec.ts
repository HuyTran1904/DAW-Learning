import { test } from "./server";
import { expect } from "@playwright/test";

test("daily controls, pad PCM, EQ dragging and enlarged layout", async ({
  page,
  server,
}) => {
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
  const btn = (name: string) => page.getByRole("button", { name, exact: true });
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
  await page.screenshot({ path: "../.local-grading/eq-explore.png" });
  await page.setViewportSize({ width: 720, height: 450 });
  await page.screenshot({
    path: "../.local-grading/eq-compact.png",
    fullPage: true,
  });
  expect(
    await page.evaluate(() => document.body.scrollWidth),
  ).toBeLessThanOrEqual(720);
});
