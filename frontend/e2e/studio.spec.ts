import { test } from "./server";
import { expect } from "@playwright/test";
import { readFile } from "node:fs/promises";
for (const width of [1366, 390])
  test(
    "five missions " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ page, server }) => {
      await page.setViewportSize({ width, height: 844 });
      const press = async (name: string) =>
        page.getByRole("button", { name, exact: true }).click();
      for (const task of ["clap", "split", "mute", "bass", "arrange"]) {
        await page.goto(server.url + "/studio?task=" + task);
        await press("Nghe mẫu");
        await press("PAT");
        await press("Phát PAT");
        await press("SONG");
        if (task === "clap") {
          await press("Clap bước 14");
          await press("Clap bước 13");
        }
        if (task === "split") {
          await press("Tách HiHat");
          await expect(page.locator(".clip")).toHaveCount(2);
        }
        if (task === "mute") {
          await press("Mute Clap");
        }
        if (task === "bass") {
          await press("Piano Roll");
          await page
            .getByLabel("Chọn nốt")
            .selectOption({ label: "Bass · A1 · tick 0" });
          const input = page.getByLabel("Độ dài", { exact: true });
          await input.fill("2400");
          await input.press("Enter");
          await press("Về lưới bước");
        }
        if (task === "arrange") {
          await press("Đặt ô 2");
          await press("Đặt ô 3");
          await press("Nhân bản pattern");
          await press("Kick bước 16");
          await press("Đặt ô 4");
        }
        await press("Phát SONG");
        await press("Kiểm tra nhiệm vụ");
        await expect(page.getByText("Đạt mục tiêu bài này")).toBeVisible();
        await page.reload();
        await expect(page.getByText("Đạt mục tiêu bài này")).toBeVisible();
        expect(
          await page
            .locator("main")
            .evaluate((el) => el.scrollWidth - el.clientWidth),
        ).toBeLessThanOrEqual(1);
      }
      await page.screenshot({
        path: "../.local-grading/studio-" + width + ".png",
      });
      for (const button of ["Xuất WAV", "Xuất MIDI SONG"]) {
        const event = page.waitForEvent("download");
        await press(button);
        const bytes = await readFile(await (await event).path());
        if (button.includes("WAV")) {
          const check = (wav: Buffer, rate: number) => {
            expect(wav.toString("ascii", 0, 4)).toBe("RIFF");
            expect(wav.readUInt16LE(20)).toBe(1);
            expect(wav.readUInt16LE(22)).toBe(1);
            expect(wav.readUInt32LE(24)).toBe(rate);
            expect(wav.readUInt16LE(34)).toBe(24);
            expect(wav.readUInt32LE(40)).toBe(rate * 3 * 9.6);
            expect(wav.length).toBe(44 + rate * 3 * 9.6);
            expect(wav.subarray(44 + rate * 3 * 8).some((b) => b !== 0)).toBeTruthy();
          };
          check(bytes, 48000);
          await page.getByLabel("WAV · PCM 24 bit").selectOption("44100");
          const second = page.waitForEvent("download");
          await press(button);
          check(await readFile(await (await second).path()), 44100);
        } else {
          expect(bytes.toString("ascii", 0, 4)).toBe("MThd");
          page.once("dialog", (dialog) => dialog.accept());
          await page.getByLabel("Mở lại dự án hoặc MIDI").setInputFiles({
            name: "export.mid",
            mimeType: "audio/midi",
            buffer: bytes,
          });
          await expect(page.getByText("Đã lưu dự án")).toBeVisible();
          await expect(page.locator(".clip")).toHaveCount(4);
        }
      }
    },
  );
