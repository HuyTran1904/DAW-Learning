import { test } from "./server";
import { expect } from "@playwright/test";
test(
  "drag clap, undo, redo, measure audio buffer, stop",
  { tag: "@pc" },
  async ({ server, page }) => {
    await page.addInitScript(() => {
      const original = AudioBufferSourceNode.prototype.start;
      AudioBufferSourceNode.prototype.start = function (...args) {
        const buffer = this.buffer!;
        const samples = buffer.getChannelData(0);
        const rms = Math.sqrt(
          samples.reduce((sum, s) => sum + s * s, 0) / samples.length,
        );
        document.body.dataset.audio = JSON.stringify({
          rms,
          length: buffer.duration,
        });
        this.context.addEventListener(
          "statechange",
          () => (document.body.dataset.context = this.context.state),
        );
        original.apply(this, args);
      };
    });
    await page.goto(server.url + "/practice/clap");
    await page.getByText("Nghe mẫu", { exact: true }).click();
    const audio = JSON.parse(
      (await page.locator("body").getAttribute("data-audio"))!,
    );
    expect(audio.rms).toBeGreaterThan(0.01);
    expect(audio.length).toBeCloseTo(2.4, 4);
    const source = page.getByLabel("Clap bước 14"),
      target = page.getByLabel("Clap bước 13");
    await source.dragTo(target);
    await expect(target).toHaveAttribute("aria-pressed", "true");
    await page.getByText("Hoàn tác").click();
    await expect(source).toHaveAttribute("aria-pressed", "true");
    await page.getByText("Làm lại").click();
    await expect(target).toHaveAttribute("aria-pressed", "true");
    await page.getByText("Nghe mẫu", { exact: true }).click();
    await page.locator("nav").getByText("Hôm nay").click();
    await expect(page.locator("body")).toHaveAttribute(
      "data-context",
      "closed",
    );
  },
);
