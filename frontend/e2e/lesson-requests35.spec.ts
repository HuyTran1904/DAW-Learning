import { expect } from "@playwright/test";
import { test } from "./server";

test("PC Coach preserves notes and meter in conversational requests", { tag: "@pc" },
  async ({ page, server }, info) => {
    test.setTimeout(60000);
    await page.setViewportSize({ width: 1366, height: 768 });
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const input = coach.getByLabel("Câu hỏi cho Coach");
    for (const [id, question] of [
      ["mt-meter", "Cho em hỏi: phân biệt 3/4 và 6/8 bằng tai thì nên bắt đầu từ đâu?"],
      ["mtlab-diminished", "Em mới học, vì sao F♯ giảm đứng được trước Sol trưởng ạ?"],
      ["fl-xy", "Em mới học, trong Fruity X-Y Controller làm điểm điều khiển di chuyển chậm hơn ạ?"],
    ]) {
      await coach.getByRole("button", { name: "Cuộc trò chuyện mới" }).click();
      await input.fill(question);
      const reply = page.waitForResponse((r) => r.url().includes("/mix-coach?"));
      await input.press("Enter");
      const a = await (await reply).json();
      expect(a.sources[0].id.startsWith(id + ":")).toBe(true);
      expect(a.observations).toHaveLength(0);
      await expect(coach.locator("article")).toContainText(a.summary);
      await coach.locator("article").screenshot({ path: info.outputPath(id + ".png") });
    }
    expect(errors).toEqual([]);
  });

test("PC plays the entered notes and keeps the line for a follow-up only", { tag: "@pc" },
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
    const input = coach.getByLabel("Câu hỏi cho Coach");
    const ask = async (text: string) => {
      await input.fill(text);
      const pending = page.waitForResponse((r) => r.url().includes("/mix-coach?"));
      await input.press("Enter");
      const reply = await pending;
      expect(new URL(reply.url()).searchParams.get("size")).toBe("0");
      return reply.json();
    };
    const first = await ask("Sol qua La đến Si thì La là nốt gì?");
    expect(first.topic).toBe("ref-line-g-a-b");
    const panel = coach.locator(".listeningComparison");
    const grid = panel.getByRole("group", { name: "Nốt và hợp âm theo thời gian" });
    await expect(grid.getByRole("button", { name: "Ô 2 · Nghỉ" })).toBeVisible();
    await panel.getByRole("button", { name: "B · Đủ ba nốt" }).click();
    await expect(coach.getByText("Đang nghe B · Đủ ba nốt", { exact: true })).toBeVisible();
    await page.keyboard.press("Escape");
    await grid.getByRole("button", { name: "Ô 2 · A4" }).press("Enter");
    await expect(panel.getByRole("slider", { name: "Vị trí trong đoạn nghe" })).toHaveValue("1");
    await coach.locator("article").screenshot({ path: info.outputPath("passing.png") });
    await panel.getByRole("button", { name: "Thử nghe giấu đáp án" }).click();
    await expect(grid).toHaveCount(0);
    await expect(panel).not.toContainText("A4");
    await panel.getByRole("button", { name: "Âm X" }).click();
    await expect(coach.getByText("Đang nghe Âm X", { exact: true })).toBeVisible();
    await page.keyboard.press("Escape");
    const deep = await ask("Tại sao lại như vậy?");
    expect(deep.topic).toBe(first.topic);
    expect(deep.clips[1].harmony).toEqual(["G4", "A4", "B4"]);
    const next = await ask("Đàn Si lên Đô rồi quay ngay về Si");
    expect(next.clips[1].harmony).toEqual(["B4", "C5", "B4"]);
    await expect(grid.getByRole("button", { name: "Ô 1 · B4" })).toBeVisible();
    const other = await ask("Cách khôi phục dự án trong FL Studio");
    expect(other.topic).not.toBe(next.topic);
    await expect(panel).toHaveCount(0);
    expect(errors).toEqual([]);
  });
