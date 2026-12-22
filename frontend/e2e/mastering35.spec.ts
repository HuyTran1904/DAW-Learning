import { expect } from "@playwright/test";
import { test } from "./server";

test("Master delivery uses the selected editor and never implies a measured peak", { tag: "@pc" },
  async ({ page, server }, info) => {
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const input = coach.getByLabel("Câu hỏi cho Coach");
    const article = coach.locator("article");
    for (const [q, source, check] of [
      ["Trong Audacity nối track trái phải vào từng kênh xuất ở đâu?", "aud-master-map", "Configure"],
      ["Lỡ chỉ xuất vùng chọn trong Audacity thì làm sao lấy cả bài?", "aud-master-range", "Entire Project"],
      ["Trong Audacity làm sao đánh dấu clipping kéo dài nhiều mẫu?", "aud-master-clipped", "Find Clipping"],
    ]) {
      await coach.getByRole("button", { name: "Cuộc trò chuyện mới" }).click();
      await input.fill(q);
      const pending = page.waitForResponse((r) => r.url().includes("/mix-coach?"));
      await input.press("Enter");
      const response = await pending;
      expect(new URL(response.url()).searchParams.get("size")).toBe("0");
      const result = await response.json();
      expect(result.topic).toBe("ref-" + source);
      expect(result.observations).toEqual([]);
      expect(result.clips).toEqual([]);
      expect(result.next_action).not.toContain(result.verify.split(" Lỗi dễ gặp")[0]);
      await expect(article.locator("a").first()).toHaveAttribute("href", /^https:\/\/manual\.audacityteam\.org\/man\//);
      await expect(article).toContainText(check);
    }
    await article.screenshot({ path: info.outputPath("clipping.png") });
  });
