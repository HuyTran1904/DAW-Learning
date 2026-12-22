import { expect } from "@playwright/test";
import { test } from "./server";

test(
  "PC Coach distinguishes a new recording from a missed take across short replies",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    const faults: string[] = [];
    page.on("pageerror", (e) => faults.push(e.message));
    page.on("request", (r) => {
      if (r.url().startsWith("http") && !r.url().startsWith(server.url + "/"))
        faults.push("external");
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const article = coach.locator("article");
    const choices = article.getByRole("group", { name: "Chọn nội dung cần ghi" });
    const input = coach.getByLabel("Câu hỏi cho Coach");
    const ask = async (text: string) => {
      await input.fill(text);
      await coach.getByText("Hỏi Coach", { exact: true }).click();
    };
    await ask("Em muốn ghi trong FL");
    await expect(choices.getByRole("button")).toHaveCount(3);
    await expect(article.locator("a")).toHaveCount(0);
    await article.screenshot({ path: info.outputPath("choose.png") });
    await choices.getByRole("button", { name: "Chuyển động núm" }).press("Enter");
    await expect(article.locator("a[href*='recording_automation.htm']")).toHaveCount(1);
    await expect(input).toHaveValue("Chuyển động núm");
    await ask("Quên nhấn Record trong FL");
    await expect(choices.getByRole("button")).toHaveCount(2);
    const pending = page.waitForRequest((r) => r.url().includes("/mix-coach?"));
    await choices.getByRole("button", { name: "Âm thanh từ micro" }).click();
    expect((await pending).postDataBuffer()?.length ?? 0).toBe(0);
    await expect(article).toContainText("Chưa có bằng chứng âm thanh đã được ghi");
    await expect(article.locator("a")).toHaveCount(0);
    await expect(choices).toHaveCount(0);
    await ask("Quên bấm Record trong FL");
    await expect(choices).toBeVisible();
    await ask("Nốt MIDI");
    await expect(article).toContainText("Dump score log");
    await expect(article.locator("a[href*='recording_scores.htm']")).toHaveCount(1);
    await ask("Quên bấm Record trong FL");
    await expect(choices).toBeVisible();
    await coach.getByRole("button", { name: "Cuộc trò chuyện mới" }).click();
    await ask("Nốt MIDI");
    await expect(article).toBeVisible();
    await expect(article).not.toContainText("Dump score log");
    expect(faults).toEqual([]);
  },
);

test("PC separates trying MIDI Out from recording notes and recalling a step roll @pc", async ({ page, server }) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto(server.url + "/studio/analyze");
  const coach = page.locator(".mixCoach");
  const input = coach.getByLabel("Câu hỏi cho Coach");
  const answer = coach.locator("article");
  for (const [question, section, manual] of [
    ["Tôi muốn thử cổng MIDI Out trong FL Studio", "MIDI Out · Port", "MIDI%20Out.htm"],
    ["Em muốn thử thu MIDI", "Note recording filter", "recording_scores.htm"],
    ["Muốn tạo cú dồn ngắn trước phách mạnh thì làm thế nào?", "Step retrigger · Rep", "channelrack.htm"],
  ]) {
    await input.fill(question);
    await input.press("Enter");
    const citation = answer.locator("a");
    await expect(citation).toHaveCount(1);
    await expect(citation).toContainText(section);
    await expect(citation).toHaveAttribute("href", new RegExp(manual.replace(".", "[.]") + "#"));
  }
  await expect(answer.getByRole("button", { name: "Nghe ví dụ A/B" })).toBeVisible();
});
