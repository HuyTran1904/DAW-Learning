import { expect } from "@playwright/test";
import { test } from "./server";

test("PC FL songwriting plays both rhythms and hides note positions in blind mode", { tag: "@pc" },
  async ({ page, server }, info) => {
    test.setTimeout(60000);
    await page.setViewportSize({ width: 1366, height: 768 });
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const input = coach.getByLabel("Câu hỏi cho Coach");
    await input.fill("Hook một nốt làm sao cho hay");
    await input.press("Enter");
    await coach.getByRole("button", { name: "Nghe ví dụ A/B" }).click();
    const panel = coach.locator(".listeningComparison");
    const grid = panel.getByRole("group", { name: "Nốt và hợp âm theo thời gian" });
    const cursor = panel.getByRole("slider", { name: "Vị trí trong đoạn nghe" });
    await expect(grid.getByRole("button")).toHaveCount(8);
    await expect(grid.getByRole("button", { name: "Ô 2 · Nghỉ" })).toBeVisible();
    await grid.getByRole("button", { name: "Ô 3 · G4" }).press("Enter");
    await expect(cursor).toHaveValue("0.75");
    await panel.getByRole("button", { name: "B · Thành hai nhóm" }).click();
    await expect.poll(async () => Number(await cursor.inputValue())).toBeGreaterThan(.8);
    await expect(grid.getByRole("button", { name: "Ô 2 · G4" })).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(cursor).toHaveValue("0");
    await panel.screenshot({ path: info.outputPath("write-steps.png") });
    await panel.getByRole("button", { name: "Thử nghe giấu đáp án" }).click();
    await expect(grid).toHaveCount(0);
    await expect(panel).not.toContainText("G4");
    await panel.getByRole("button", { name: "Âm X" }).click();
    await expect.poll(async () => Number(await cursor.inputValue())).toBeGreaterThan(.1);
    expect(errors).toEqual([]);
  });

test("PC writing lyrics is distinct from recalling repeated mistakes", { tag: "@pc" },
  async ({ page, server }) => {
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const input = coach.getByLabel("Câu hỏi cho Coach");
    for (const text of [
      "Viết lời bridge sao cho không lặp lại verse",
      "Viet loi bridge sao cho khong lap lai verse",
    ]) {
      await coach.getByRole("button", { name: "Cuộc trò chuyện mới" }).click();
      await input.fill(text);
      await input.press("Enter");
      await expect(coach.locator("article a[href*='splice.com/blog/']")).toHaveCount(1);
    }
    await coach.getByRole("button", { name: "Cuộc trò chuyện mới" }).click();
    await input.fill("Em thường mắc lỗi nào nhất?");
    await input.press("Enter");
    await expect(coach).toContainText("Chưa đủ lần tự đánh giá");
  });
