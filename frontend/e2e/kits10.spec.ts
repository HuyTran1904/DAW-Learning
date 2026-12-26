import { test } from "./server";
import { expect } from "@playwright/test";

test("Drum kit preview, cancel and choke @pc", async ({
  page,
  server,
}, info) => {
  await page.addInitScript(() => {
    const start = AudioBufferSourceNode.prototype.start;
    const stop = AudioBufferSourceNode.prototype.stop;
    AudioBufferSourceNode.prototype.start = function (...args) {
      if (this.buffer)
        document.body.dataset.latest = String(this.buffer.duration);
      start.apply(this, args);
    };
    AudioBufferSourceNode.prototype.stop = function (...args) {
      if (this.buffer?.duration === 1.18 && args[0])
        document.body.dataset.choke = String(
          args[0] - this.context.currentTime,
        );
      stop.apply(this, args);
    };
  });
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto(server.url + "/practice");
  const pick = page.getByRole("button", { name: "Bộ · Pop" });
  await pick.click();
  const dialog = page.getByRole("dialog");
  const select = dialog.getByRole("combobox");
  await expect(select.locator("option")).toHaveCount(12);
  await select.selectOption("Trap");
  await dialog.getByRole("button", { name: /Hat mở/ }).click();
  await expect(page.locator("body")).toHaveAttribute("data-latest", "1.18");
  await dialog.getByRole("button", { name: /Hat kín/ }).click();
  const choke = Number(await page.locator("body").getAttribute("data-choke"));
  expect(choke).toBeGreaterThan(0);
  expect(choke).toBeLessThan(0.025);
  await page.screenshot({ path: info.outputPath("kit.png") });
  await page.keyboard.press("Escape");
  await pick.click();
  await expect(select).toHaveValue("Pop");
  await select.selectOption("Acoustic");
  await dialog.getByText("Dùng bộ này").click();
  await expect(page.locator(".pads")).toContainText("Ride");
  await page.getByRole("button", { name: "Phát nhịp" }).click();
  await page.getByRole("button", { name: "Dừng nhịp" }).click();
});
