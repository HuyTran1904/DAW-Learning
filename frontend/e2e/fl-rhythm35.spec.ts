import { expect } from "@playwright/test";
import { test } from "./server";

test("PC FL rhythm timeline follows beat seeks and hides timing clues in blind playback", { tag: "@pc" },
  async ({ page, server }, info) => {
    test.setTimeout(60000);
    await page.setViewportSize({ width: 1366, height: 768 });
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("request", (r) => {
      if (r.url().startsWith("http") && !r.url().startsWith(server.url + "/")) errors.push("external");
    });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const panel = coach.locator(".listeningComparison");
    const ask = coach.getByLabel("Câu hỏi cho Coach");
    const timeline = panel.getByRole("group", { name: "Thời điểm từng cú gõ" });
    const cursor = panel.getByRole("slider", { name: "Vị trí trong đoạn nghe" });
    const button = (name: string) => panel.getByRole("button", { name });
    await ask.fill("Chỉ muốn một cú snare trễ hơn một chút");
    await ask.press("Enter");
    await coach.getByRole("button", { name: "Nghe ví dụ A/B" }).click();
    await expect(timeline.getByRole("button")).toHaveCount(4);
    await expect(timeline.getByRole("button").nth(1)).toHaveAccessibleName(/trùng mốc/);
    await button("B · Muộn một cú").click();
    await expect.poll(async () => Number(await cursor.inputValue())).toBeGreaterThan(.1);
    await page.keyboard.press("Escape");
    const second = timeline.getByRole("button", { name: /Phách 2 · sau mốc 75 ms/ });
    await second.focus();
    await second.press("Enter");
    await expect(cursor).toHaveValue("0.75");
    await expect(second).toHaveAttribute("aria-current", "step");
    const left = await timeline.locator("i").nth(1).evaluate((el) =>
      (el.getBoundingClientRect().left - el.parentElement!.getBoundingClientRect().left)
      / el.parentElement!.getBoundingClientRect().width);
    expect(left).toBeCloseTo(.275, 2);
    await panel.screenshot({ path: info.outputPath("fl-rhythm.png") });
    const show = panel.getByRole("checkbox", { name: "Hiện sơ đồ nhịp" });
    await show.uncheck();
    await expect(timeline).toHaveCount(0);
    await show.check();
    await button("Thử nghe giấu đáp án").click();
    await expect(timeline).toHaveCount(0);
    await expect(panel.getByRole("img")).toHaveCount(0);
    await expect(panel).not.toContainText("75 ms");
    await button("Âm X").click();
    await expect.poll(async () => Number(await cursor.inputValue())).toBeGreaterThan(.1);
    await panel.screenshot({ path: info.outputPath("fl-rhythm-blind.png") });
    await coach.getByRole("button", { name: "Cuộc trò chuyện mới" }).click();
    await ask.fill("Tốc độ rải trong Channel Settings");
    await ask.press("Enter");
    await coach.getByRole("button", { name: "Nghe ví dụ A/B" }).click();
    await button("B · Bốn nốt mỗi phách").click();
    await expect(timeline.locator("i")).toHaveCount(16);
    await page.keyboard.press("Escape");
    await expect(panel.locator(".rhythmReadout")).toContainText("4 tiếng cách nhau 187,5 ms");
    await panel.screenshot({ path: info.outputPath("fl-rhythm-arp.png") });
    expect(errors).toEqual([]);
  });
