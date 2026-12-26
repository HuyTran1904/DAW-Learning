import { expect } from "@playwright/test";
import { test } from "./server";

test("PC FL Jersey club keeps the three hits aligned with the displayed beat", { tag: "@pc" },
  async ({ page, server }, info) => {
    test.setTimeout(60000);
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const ask = coach.getByLabel("Câu hỏi cho Coach");
    await ask.fill("Jersey club đặt trống thế nào");
    await ask.press("Enter");
    await coach.getByRole("button", { name: "Nghe ví dụ A/B" }).click();
    const panel = coach.locator(".listeningComparison");
    const timeline = panel.getByRole("group", { name: "Thời điểm từng cú gõ" });
    const cursor = panel.getByRole("slider", { name: "Vị trí trong đoạn nghe" });
    const second = timeline.getByRole("button").nth(1);
    await expect(second).toHaveAccessibleName(/Không có tiếng mới/);
    await panel.getByRole("button", { name: "B · Nhóm 3+3+2" }).click();
    await expect.poll(async () => Number(await cursor.inputValue())).toBeGreaterThan(.1);
    await page.keyboard.press("Escape");
    await expect(second).toHaveAccessibleName(/sau mốc 375 ms/);
    await expect(timeline.locator("i")).toHaveCount(3);
    const positions = await timeline.locator("i").evaluateAll((hits) =>
      hits.map((el) => (el as HTMLElement).style.left));
    expect(positions).toEqual(["0%", "37.5%", "75%"]);
    await second.press("Enter");
    await expect(cursor).toHaveValue("0.75");
    await panel.screenshot({ path: info.outputPath("jersey.png") });
    await panel.getByRole("button", { name: "Thử nghe giấu đáp án" }).click();
    await expect(timeline).toHaveCount(0);
    await expect(panel).not.toContainText("375 ms");
  });

test("PC Coach uses the genre field for a missing style and respects a named override", { tag: "@pc" },
  async ({ page, server }, info) => {
    test.setTimeout(60000);
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const genre = coach.getByLabel("Thể loại (tùy chọn)");
    const input = coach.getByLabel("Câu hỏi cho Coach");
    await genre.fill("Techno");
    for (const [question, lesson, label] of [
      ["Làm sao viết bass chạy đều", "techno", "B · Bốn tiếng"],
      ["Cách viết bass reggaeton", "dem", "B · Đi theo hợp âm"],
    ]) {
      await input.fill(question);
      const pending = page.waitForResponse((r) => r.url().includes("/mix-coach?"));
      await input.press("Enter");
      const answer = await (await pending).json();
      expect(answer.topic).toBe("ref-fl-style-" + lesson);
      await expect(genre).toHaveValue("Techno");
      await coach.getByRole("button", { name: "Nghe ví dụ A/B" }).click();
      const panel = coach.locator(".listeningComparison");
      await panel.getByRole("button", { name: label }).click();
      await expect(coach.getByText("Đang nghe " + label, { exact: true })).toBeVisible();
      await page.keyboard.press("Escape");
      await panel.screenshot({ path: info.outputPath("genre-" + lesson + ".png") });
      await coach.getByRole("button", { name: "Cuộc trò chuyện mới" }).click();
    }
  });
