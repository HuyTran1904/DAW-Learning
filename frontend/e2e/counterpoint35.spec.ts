import { expect } from "@playwright/test";
import { test } from "./server";

test(
  "PC follows a tie across two voices, then hides and isolates a part",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    await page.setViewportSize({ width: 1280, height: 720 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const ask = coach.getByLabel("Câu hỏi cho Coach");
    await ask.fill("Bài đối âm loại 4 giữ nốt qua phách mạnh rồi giải khi nào?");
    await ask.press("Enter");
    const player = coach.locator(".coachPlayer");
    const notes = player.getByRole("group", { name: "Nốt của từng bè" });
    const step = notes.getByRole("button").nth(2);
    await expect(step).toHaveAccessibleName("Cột 3, giai điệu Ngân Đô4, bè nền Sol3");
    await step.press("Enter");
    await expect(player.getByLabel("Vị trí trong đoạn nghe")).toHaveValue("1.5");
    await expect(step).toHaveAttribute("aria-current", "step");
    expect(await player.evaluate((el) => el.scrollWidth <= el.clientWidth)).toBeTruthy();
    // The start of column three must line up with the waveform playhead.
    const column = await step.boundingBox();
    const waveform = await player.getByRole("img").boundingBox();
    if (!column || !waveform) throw Error("Missing score or waveform");
    expect(Math.abs(column.x - waveform.x - waveform.width / 2)).toBeLessThan(3);
    await player.screenshot({ path: info.outputPath("two-voices.png") });
    await player.getByLabel("Lặp đoạn", { exact: true }).check();
    await player.getByLabel("Tốc độ nghe").selectOption("0.5");
    await player.getByRole("button", { name: "B · Hai bè" }).click();
    await expect(coach).toContainText("Đang nghe B · Hai bè");
    await expect(step).toHaveAccessibleName("Cột 3, giai điệu Đô4, bè nền Sol3");
    await player.getByRole("button", { name: "A · Giai điệu" }).click();
    await expect(coach).toContainText("Đang nghe A · Giai điệu");
    await expect(step).toHaveAccessibleName(/Ngân Đô4, bè nền Tắt/);
    await player.getByLabel("Hiện nốt hai bè").uncheck();
    await expect(notes).toHaveCount(0);
    await player.getByRole("button", { name: "Bè nền" }).click();
    await expect(coach).toContainText("Đang nghe Bè nền");
    await player.getByLabel("Hiện nốt hai bè").check();
    await expect(step).toHaveAccessibleName(/giai điệu Tắt, bè nền Sol3/);
    await page.keyboard.press("Escape");
    await expect(coach).toContainText("Đã dừng");
    await ask.fill("Cách gõ liên ba giả trên lưới tám bước");
    await ask.press("Enter");
    await expect(player.getByRole("group", { name: "Các bước của mẫu nhịp" })).toBeVisible();
    await expect(notes).toHaveCount(0);
  },
);
