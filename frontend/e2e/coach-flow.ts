import { capturePrefix } from "./capture-path";
import { expect, type Page } from "@playwright/test";
export function fixture(invert: boolean) {
  const rate = 16000,
    bytes = rate * 8 * 4;
  const data = Buffer.alloc(44 + bytes);
  data.write("RIFF");
  data.writeUInt32LE(bytes + 36, 4);
  data.write("WAVEfmt ", 8);
  data.writeUInt32LE(16, 16);
  data.writeUInt16LE(1, 20);
  data.writeUInt16LE(2, 22);
  data.writeUInt32LE(rate, 24);
  data.writeUInt32LE(rate * 4, 28);
  data.writeUInt16LE(4, 32);
  data.writeUInt16LE(16, 34);
  data.write("data", 36);
  data.writeUInt32LE(bytes, 40);
  for (let i = 0; i < rate * 8; i++) {
    const value = Math.round(16000 * Math.sin((i * 440 * 2 * Math.PI) / rate));
    data.writeInt16LE(value, 44 + i * 4);
    data.writeInt16LE(
      invert && i >= 4 * rate && i < 4.5 * rate ? -value : value,
      46 + i * 4,
    );
  }
  return { name: "controlled.wav", mimeType: "audio/wav", buffer: data };
}
export async function compareCoach(page: Page) {
  const click = (s: string) => page.getByText(s, { exact: true }).click();
  await page.getByLabel("Chọn âm thanh").setInputFiles(fixture(true));
  expect(
    await page
      .getByText("Dùng Ollama trên máy")
      .evaluate((el) => el.getBoundingClientRect().height),
  ).toBeLessThan(40);
  await click("Hỏi Coach");
  await expect(page.locator(".mixCoach")).toContainText("4.000–4.500 s");
  await expect(page.locator(".mixCoach a[href*=mixer]")).toBeVisible();
  await click("A · Gốc");
  await expect(page.locator(".mixCoach")).toContainText("Đã nghe hết mốc");
  await click("A · Mono");
  await expect(page.locator(".mixCoach")).toContainText("Đã nghe hết mốc");
  await click("Đo lại bản B");
  await page.getByLabel("Chọn bản B").setInputFiles(fixture(false));
  await page.getByLabel("Tôi đã căn cùng mốc").check();
  await click("Đối chiếu tại mốc A");
  await expect(page.locator(".mixCoach")).toContainText("B · RMS mono");
  await click("B · Mono");
  await page
    .locator(".mixCoach")
    .screenshot({
      path:
        capturePrefix("coach-3") +
        "mix" +
        page.viewportSize()?.width +
        ".png",
    });
}
