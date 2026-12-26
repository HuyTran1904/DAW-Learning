import { expect } from "@playwright/test";
import { test } from "./server";
import { fixture } from "./coach-flow";

test(
  "PC marker map reads a local WAV, seeks through a transition and clears stale results",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("request", (r) => {
      if (r.url().startsWith("http") && !r.url().startsWith(server.url + "/"))
        errors.push("external");
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const ui = page.locator(".mixCoach");
    const click = (text: string) => ui.getByText(text, { exact: true }).click();
    await ui.getByText(/Nộp bài · MIDI/).click();
    await click("Verse và hook");
    const file = fixture(false);
    for (let i = 0; i < 16000 * 8; i++) {
      const offset = 44 + i * 4;
      const factor = i < 32000 ? 0.2 : i < 64000 ? 0.5 : i < 96000 ? 1 : 0.35;
      const value = Math.round(file.buffer.readInt16LE(offset) * factor);
      file.buffer.writeInt16LE(value, offset);
      file.buffer.writeInt16LE(-value, offset + 2);
    }
    await ui.getByLabel("Bản phối WAV").setInputFiles(file);
    await ui.getByLabel("Đo toàn bài theo mốc").check();
    await click("Thêm mốc");
    await click("Thêm mốc");
    await ui.getByRole("button", { name: "Bỏ mốc 3" }).click();
    await click("Thêm mốc");
    for (const [i, label] of ["Intro", "Verse", "Chorus", "Outro"].entries()) {
      await ui.getByLabel("Phần " + (i + 1)).selectOption(label);
      if (i) await ui.getByLabel("Giây " + (i + 1)).fill(String(i * 2));
    }
    await ui.getByLabel("Giây 3").fill("2");
    await click("Kiểm tra bài");
    await expect(ui).toContainText("Sắp xếp mốc tăng dần");
    await ui.getByLabel("Giây 3").fill("4");
    await click("Kiểm tra bài");
    const map = ui.locator(".energyMap");
    await expect(map.locator("rect")).toHaveCount(16);
    await expect(map).toContainText("+6.02 dB");
    await map.getByRole("button", { name: /Chorus/ }).click();
    await expect(map).toContainText("Đang nghe từ 2.500 s");
    await page.keyboard.press("Escape");
    await expect(map).not.toContainText("Đang nghe từ");
    await map.screenshot({ path: info.outputPath("energy.png") });
    await map.getByRole("img").click();
    await expect(map).toContainText("Đang nghe từ");
    await click("Dừng bản phối");
    await expect(map).not.toContainText("Đang nghe từ");
    await ui.getByLabel("Giây 3").fill("4.5");
    await expect(map).toHaveCount(0);
    await click("Kiểm tra bài");
    await expect(map).toContainText("4.500 s");
    await ui.getByLabel("Bản phối WAV").setInputFiles([]);
    await expect(map).toHaveCount(0);
    expect(errors).toEqual([]);
  },
);
