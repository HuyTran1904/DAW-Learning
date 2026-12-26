import { expect } from "@playwright/test";
import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "./server";

let work: string;
test.beforeAll(() => {
  work = mkdtempSync(join(tmpdir(), "coach-listen-"));
  execFileSync(
    process.platform === "win32"
      ? ".venv/Scripts/python.exe"
      : ".venv/bin/python",
    [
      "-m",
      "tools.listening_pack",
      "--output",
      join(work, "auditions"),
      "--index",
      join(work, "index"),
    ],
    { cwd: "..", windowsHide: true }, // Developer fixture generator. Only the tested server runs in DAW_TEST_ROOT.
  );
});
test.afterAll(() => {
  if (work) rmSync(work, { recursive: true, force: true });
});

for (const [genre, name] of [
  ["R&B", "RB-1"],
  ["Trap", "Trap-2"],
  ["Pop", "Pop-3"],
]) {
  test(
    "controlled audition " + genre,
    { tag: "@pc" },
    async ({ page, server }) => {
      test.setTimeout(65000);
      await page.clock.setFixedTime(new Date("2026-10-01T09:00:00+07:00"));
      await page.goto(server.url + "/studio/analyze");
      const ui = page.locator(".mixCoach");
      const click = (s: string) => ui.getByText(s, { exact: true }).click();
      const memory = ui.getByText(/Ghi nhớ trên máy ·/);
      const identify = async () => {
        await memory.click();
        await ui.getByLabel("Hồ sơ Coach").fill("Tai");
        await ui.getByLabel("Dự án học").fill(name);
      };
      await identify();
      await page
        .getByLabel("Chọn âm thanh")
        .setInputFiles(join(work, "auditions", name, "A.wav"));
      await ui.getByLabel("Mục tiêu buổi học").fill("Giữ tiếng ở loa mono");
      await ui.getByLabel("Thể loại (tùy chọn)").fill(genre);
      await ui.getByLabel("Câu hỏi cho Coach").fill("Gộp mono tại 4,2s");
      await click("Hỏi Coach");
      await expect(ui).toContainText("4.000–4.500 s");
      await ui.getByLabel("Lặp đoạn").check();
      await click("A · Gốc");
      await expect(ui).toContainText("Đang nghe A");
      await click("A · Mono");
      await expect(ui).toContainText("Đang nghe A · Mono");
      await click("Dừng nghe");
      await click("Đo lại bản B");
      await ui
        .getByLabel("Chọn bản B")
        .setInputFiles(join(work, "auditions", name, "B.wav"));
      await ui.getByLabel("Tôi đã căn cùng mốc").check();
      await click("Đối chiếu tại mốc A");
      await expect(ui).toContainText("B · RMS mono");
      await click("B · Mono");
      await expect(ui).toContainText("Đang nghe B · Mono");
      await click("Dừng nghe");
      await click("Bài tập và lịch ôn");
      await click("Hẹn ôn ngày mai");
      const plan = await ui.getByLabel("Bài ôn và ngày hẹn").inputValue();
      expect(plan).toContain("2/10/2026");
      await click("Lưu mục tiêu và bài ôn");
      await page.clock.setFixedTime(new Date("2026-10-02T09:00:00+07:00"));
      await page.reload();
      await identify();
      await click("Mở hồ sơ");
      await expect(ui.getByLabel("Bài ôn và ngày hẹn")).toHaveValue(plan);
      await expect(ui.getByLabel("Mục tiêu buổi học")).toHaveValue(
        "Giữ tiếng ở loa mono",
      );
    },
  );
}
