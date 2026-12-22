import { expect } from "@playwright/test";
import { test } from "./server";

test(
  "PC Coach goes from a plain MIDI editing question to an audible change and releases the previous example",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    test.setTimeout(60000);
    const faults: string[] = [];
    page.on("pageerror", (e) => faults.push(e.message));
    page.on("request", (request) => {
      if (request.url().startsWith("http") && !request.url().startsWith(server.url + "/"))
        faults.push("external");
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const article = coach.locator("article");
    const input = coach.getByLabel("Câu hỏi cho Coach");
    const button = (name: string) => article.getByRole("button", { name, exact: true });
    const slider = article.getByLabel("Vị trí trong đoạn nghe");
    for (const [text, topic, sample] of [
      ["Trong Live 12 chèn một tiếng gõ nhẹ ngay trước snare", "ornament", "B · Thêm tiếng phụ"],
      ["Muốn kéo nốt cho liền tiếng đến nốt tiếp theo trong Ableton", "span", "B · Ngắt tiếng"],
      ["Trong Ableton làm các nốt MIDI nhanh dần ở cuối", "warp", "B · Nhanh dần"],
    ]) {
      await input.fill(text);
      const pending = page.waitForResponse((r) => r.url().includes("/mix-coach?"));
      await input.press("Enter");
      const answer = await (await pending).json();
      expect(answer.topic).toBe("ref-live-midi-" + topic);
      expect(answer.clips).toHaveLength(0);
      if (topic === "span") {
        await expect(article.locator("h3")).toContainText("liền tiếng");
        await expect(article).toContainText("Legato nối tiếng");
      }
      await expect(slider).toHaveCount(0);
      const demo = page.waitForResponse((r) => r.url().includes("/mix-coach?"));
      await button("Nghe ví dụ A/B").click();
      const response = await demo;
      expect(new URL(response.url()).searchParams.get("size")).toBe("0");
      expect((await response.json()).sources).toEqual(answer.sources);
      await button(sample).click();
      await expect(coach).toContainText("Đang nghe " + sample);
      await expect.poll(async () => Number(await slider.inputValue())).toBeGreaterThan(.1);
      const practice = article.locator("details").filter({ hasText: "Bài tập và lịch ôn" });
      if (!(await practice.locator("summary").evaluate((el) => el.parentElement?.hasAttribute("open"))))
        await practice.locator("summary").click();
      const parts = practice.locator(".practiceGuide dd");
      await expect(parts).toHaveCount(3);
      await expect(parts.first()).toHaveText(answer.practice);
      await expect(article.locator(".sourceCoverage")).toHaveText("Giải thích và cách kiểm tra");
      await article.screenshot({ path: info.outputPath(topic + ".png") });
    }
    await page.keyboard.press("Escape");
    await expect(slider).toHaveValue("0");
    const task = await article.locator(".practiceGuide dd").first().innerText();
    await button("Hẹn ôn ngày mai").click();
    await coach.getByText(/Ghi nhớ trên máy ·/).click();
    const review = await coach.getByLabel("Bài ôn và ngày hẹn").inputValue();
    expect(review.endsWith(task)).toBe(true);
    expect(review).not.toContain("Lỗi dễ gặp");
    await article.getByText("Tự đánh giá sau khi luyện", { exact: true }).click();
    await button("Cần tập lại").click();
    await coach.getByText("Lịch ôn · 1 kỹ năng", { exact: true }).click();
    await expect(coach.getByText(/Time Warp · cần tập lại 1\/1/)).toBeVisible();
    expect(faults).toEqual([]);
  },
);

test(
  "PC Coach asks for the tool when a copied goal omits the product",
  { tag: "@pc" },
  async ({ page, server }) => {
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const article = coach.locator("article");
    const input = coach.getByLabel("Câu hỏi cho Coach");
    await input.fill("Liên hệ vị trí EQ với tên nốt");
    await input.press("Enter");
    const choice = article.getByRole("group", { name: "Chọn bài theo công cụ" });
    await expect(choice).toBeVisible();
    await expect(article.locator("a")).toHaveCount(0);
    const response = page.waitForResponse((r) => r.url().includes("/mix-coach?"));
    await choice.getByRole("button", { name: "Pro Q đổi trục tần số thành bàn phím piano ở đâu?", exact: true }).click();
    const selected = await response;
    expect(new URL(selected.url()).searchParams.get("size")).toBe("0");
    expect((await selected.json()).sources[0].id).toMatch(/^ff-q-piano:/);
    await expect(article.locator("a[href*='fabfilter.com']")).toHaveCount(1);
    await expect(choice).toHaveCount(0);
  },
);
