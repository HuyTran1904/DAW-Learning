import { test } from "./server";
import { expect } from "@playwright/test";
test("Synchronized ABX keeps both clocks running @pc", async ({
  page,
  server,
}, info) => {
  await page.addInitScript(() => {
    const start = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function (...a) {
      if (
        this.buffer?.duration === 2 &&
        this.buffer.getChannelData(0).some((v) => v > 0.001)
      )
        document.body.dataset.starts =
          (document.body.dataset.starts ?? "") + a[0] + ",";
      start.apply(this, a);
    };
  });
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto(server.url + "/studio");
  await page.getByText("Phòng nghe nhạc cụ · A/B/X").click();
  const btn = (name: string) => page.getByRole("button", { name, exact: true });
  await expect(btn("X giống A")).toBeDisabled();
  await expect(page.locator("body")).not.toHaveAttribute("data-starts");
  for (const c of ["A", "B", "X"]) {
    await btn("Nghe " + c).click();
    await expect(btn("Nghe " + c)).toHaveAttribute("aria-pressed", "true");
    await page.waitForTimeout(260);
  }
  const starts = (await page
    .locator("body")
    .getAttribute("data-starts"))!.split(",");
  expect(starts).toEqual([starts[0], starts[0], ""]);
  await page.screenshot({ path: info.outputPath("listen.png") });
  await btn("X giống A").click();
  await btn("Lượt khác").click();
  await expect(btn("X giống A")).toBeDisabled();
  for (const group of ["Bass", "Phím", "Synth"]) {
    await btn(group).click();
    await btn("Nghe B").click();
    await btn("Dừng").click();
  }
  const promise = page.waitForEvent("download");
  await btn("Tải B · WAV 48 kHz / 24 bit").click();
  expect((await promise).suggestedFilename()).toBe("B.wav");
});

test("Audio output rejection can be retried and navigation releases context @pc", async ({
  page,
  server,
}) => {
  await page.addInitScript(() => {
    const resume = AudioContext.prototype.resume;
    let first = true;
    AudioContext.prototype.resume = function () {
      if (first) {
        first = false;
        return Promise.reject(Error("Simulated blocked device"));
      }
      this.addEventListener("statechange", () => {
        document.body.dataset.device = this.state;
      });
      return resume.call(this);
    };
  });
  await page.goto(server.url + "/studio/sound");
  const listen = page.getByRole("button", { name: "Nghe A", exact: true });
  await listen.click();
  await expect(page.getByRole("alert")).toContainText("Kiểm tra thiết bị");
  await listen.click();
  await expect(page.locator("body")).toHaveAttribute("data-device", "running");
  await page.getByRole("link", { name: "Hôm nay", exact: true }).click();
  await expect(page.locator("body")).toHaveAttribute("data-device", "closed");
});
