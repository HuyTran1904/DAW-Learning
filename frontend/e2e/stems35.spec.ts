import { expect } from "@playwright/test";
import { test } from "./server";
import { fixture } from "./coach-flow";

test(
  "PC local activity by section, threshold, solo, retry and file isolation",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    const errors: string[] = [];
    const headers: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("request", (r) => {
      if (r.url().startsWith("http") && !r.url().startsWith(server.url + "/"))
        errors.push("external");
      if (r.url().includes("/studio-review?"))
        headers.push(JSON.stringify(r.headers()));
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const ui = page.locator(".mixCoach");
    await ui.getByText(/Nộp bài · MIDI/).click();
    await ui.getByText("Verse và hook", { exact: true }).click();
    await ui.getByLabel("Đo toàn bài theo mốc").check();
    await ui.getByLabel("Phần 1").selectOption("Verse");
    await ui.getByLabel("Phần 2").selectOption("Chorus");
    await ui.getByLabel("Giây 2").fill("4");
    await ui.getByLabel("Bản phối WAV").setInputFiles(fixture(false));
    await ui.getByText("Kiểm tra bài", { exact: true }).click();
    const box = ui.locator(".stemActivity");
    await box.locator("summary").click();
    const a = { ...fixture(false), name: "private-lead.wav" },
      b = { ...fixture(false), name: "private-keys.wav" };
    a.buffer.fill(0, 44 + 4 * 16000 * 4);
    b.buffer.fill(0, 44, 44 + 4 * 16000 * 2);
    for (let i = 44; i < b.buffer.length; i += 2)
      b.buffer.writeInt16LE(Math.round(b.buffer.readInt16LE(i) * 0.05), i);
    const choose = box.locator('input[type="file"]'),
      aligned = box.getByRole("checkbox");
    const measure = box.getByRole("button", { name: "Đo các bè" });
    await choose.setInputFiles([a, b]);
    await expect(measure).toBeDisabled();
    await aligned.check();
    await measure.click();
    await expect(box).toContainText("1.50 bè · tối đa 2");
    await box.getByRole("button", { name: /Chorus/ }).click();
    await expect(box.locator("progress").first()).toHaveAttribute("value", "0");
    await expect(box.locator("progress").last()).toHaveAttribute(
      "value",
      "100",
    );
    await box.getByRole("button", { name: /Bè 2/ }).click();
    await expect(ui.locator(".energyMap")).toContainText(
      "Đang nghe từ 2.500 s · private-keys.wav",
    );
    await page.keyboard.press("Escape");
    await expect(box.getByRole("button", { name: /Bè 2/ })).toHaveAttribute(
      "aria-pressed",
      "false",
    );
    await box.screenshot({ path: info.outputPath("activity.png") });
    await box.getByRole("slider").fill("-20");
    await expect(box.locator("progress").last()).toHaveAttribute("value", "0");
    expect(headers).toHaveLength(3);
    expect(headers.join("")).not.toContain("private-");
    const bad = fixture(false);
    bad.buffer.writeUInt32LE(32000, 24);
    bad.buffer.writeUInt32LE(128000, 28);
    await choose.setInputFiles([a, bad]);
    await expect(aligned).not.toBeChecked();
    await aligned.check();
    await measure.click();
    await expect(box).toContainText("Kiểm tra bè 2");
    await expect(box.locator("progress")).toHaveCount(0);
    await choose.setInputFiles([b, a]);
    await aligned.check();
    await measure.click();
    await expect(box.locator("progress")).toHaveCount(2);
    await box.locator("summary").click();
    await expect(box.locator("progress")).toHaveCount(0);
    expect(errors).toEqual([]);
  },
);
