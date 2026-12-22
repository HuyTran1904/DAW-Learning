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
