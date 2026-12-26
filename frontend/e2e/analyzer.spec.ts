import { test } from "./server";
import { expect } from "@playwright/test";
function source(seconds: number) {
  const rate = seconds === 300 ? 48000 : 44100;
  const bytes = seconds === 300 ? 3 : 2;
  const size = rate * seconds * 2 * bytes;
  const data = Buffer.alloc(44 + size);
  data.write("RIFF");
  data.writeUInt32LE(size + 36, 4);
  data.write("WAVEfmt ", 8);
  data.writeUInt32LE(16, 16);
  data.writeUInt16LE(1, 20);
  data.writeUInt16LE(2, 22);
  data.writeUInt32LE(rate, 24);
  data.writeUInt32LE(rate * 2 * bytes, 28);
  data.writeUInt16LE(2 * bytes, 32);
  data.writeUInt16LE(bytes * 8, 34);
  data.write("data", 36);
  data.writeUInt32LE(size, 40);
  for (let i = 0; i < rate; i++)
    data.writeIntLE(
      Math.round(
        Math.sin((i * 440 * 2 * Math.PI) / rate) * 2 ** (bytes * 8 - 3),
      ),
      data.length - (i + 1) * bytes * 2,
      bytes,
    );
  return data;
}
for (const width of [1366, 390])
  test(
    "analyzer " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ server, page }, info) => {
      const fs = await import("node:fs/promises");
      await page.setViewportSize({ width, height: 844 });
      await page.goto(server.url + "/studio/analyze");
      for (const seconds of width === 390 ? [12] : [120, 300]) {
        const path = info.outputPath("test-" + seconds + ".wav");
        await fs.writeFile(path, source(seconds));
        await page.locator("input[type=file]").setInputFiles(path);
        const response = page.waitForResponse((r) =>
          r.url().includes("/api/v1/analyze"),
        );
        await page
          .getByText(seconds === 120 ? "Đo âm thanh" : "Đo 10 giây cuối", {
            exact: true,
          })
          .click();
        expect((await response).status()).toBe(200);
        await expect(
          page.getByText(
            seconds === 120
              ? /0.000–120.000/
              : seconds === 300
                ? /290.000–300.000/
                : /2.000–12.000/,
          ),
        ).toBeVisible();
        await page.getByText("Nghe đoạn đã đo").click();
        await expect
          .poll(() =>
            page.locator("audio").evaluate((el: HTMLAudioElement) => el.paused),
          )
          .toBe(false);
        await page.getByText("Dừng", { exact: true }).click();
      }
      await page.getByLabel("Tên dự án").fill("Thư viện thử");
      await page.getByLabel("Phiên bản", { exact: true }).fill("Bản một");
      await page.getByText("Lưu phiên bản").click();
      await expect(page.getByRole("status")).toHaveText("Đã lưu phiên bản");
      await page.getByText("Lịch sử dự án →").click();
      await expect(
        page.getByRole("combobox", { name: "Bản B", exact: true }),
      ).toContainText("Bản một");
      await page.reload();
      await expect(page.getByText("Sample peak (dBFS)")).toBeVisible();
      await page.screenshot({
        path: "../.local-grading/history-v2-" + width + ".png",
      });
    },
  );
