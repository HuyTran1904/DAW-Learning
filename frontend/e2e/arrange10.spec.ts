import { test } from "./server";
import { expect } from "@playwright/test";
import { readFile } from "node:fs/promises";
test("Arrangement worker keeps five stems in phase @pc", async ({
  page,
  server,
}, info) => {
  await page.addInitScript(() => {
    const start = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function (...args) {
      if (this.buffer?.sampleRate === 48000)
        document.body.dataset.sync =
          (document.body.dataset.sync ?? "") + args[0] + ",";
      start.apply(this, args);
    };
  });
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto(server.url + "/studio/arrange");
  const ui = page.locator(".arrange10");
  await ui.getByLabel("Độ dài").selectOption("24");
  await ui.getByText("Câu chính · ô 5").click();
  const button = ui.getByText("Phát bản phối");
  await expect(button).toBeEnabled({ timeout: 20000 });
  await button.click();
  const starts = (await page.locator("body").getAttribute("data-sync"))!
    .split(",")
    .slice(0, -1);
  expect(starts).toHaveLength(5);
  expect(new Set(starts).size).toBe(1);
  await ui.getByRole("group", { name: "Bass" }).getByText("Solo").click();
  await ui.getByRole("button", { name: /chuyển A\/B/ }).click();
  await page.screenshot({ path: info.outputPath("arrange.png") });
  await ui.getByText("Dừng", { exact: true }).click();
  console.log(await ui.locator("small").innerText());
  for (const label of ["MIDI gốc", "WAV Bass", "WAV bản đang nghe"]) {
    const promise = page.waitForEvent("download");
    await ui.getByText(label, { exact: true }).click();
    const file = await promise;
    const data = await readFile(await file.path());
    if (label === "MIDI gốc") expect(data.toString("ascii", 0, 4)).toBe("MThd");
    else
      expect(data.readUInt32LE(40)).toBe(
        Math.round((48000 * 24 * 240) / 94) * 3,
      );
  }
});
