import { expect } from "@playwright/test";
import { fixture } from "./coach-flow";
import { test } from "./server";

test("PC recalls the same public FL Studio chapter without sending the learner's attachment",
  { tag: "@pc" }, async ({ page, server }, info) => {
    test.setTimeout(60000);
    const errors: string[] = [];
    const sizes: number[] = [];
    page.on("pageerror", err => errors.push(err.message));
    page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
    page.on("request", request => {
      if (!request.url().startsWith("http")) return;
      const url = new URL(request.url());
      if (url.origin !== server.url) errors.push("external");
      if (url.pathname === "/api/v1/mix-coach") sizes.push(Number(url.searchParams.get("size")));
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const ui = page.locator(".mixCoach");
    const article = ui.locator("article");
    const memory = ui.getByText(/Ghi nhớ trên máy ·/);
    const input = ui.getByLabel("Câu hỏi cho Coach");
    const panel = ui.getByRole("region", { name: "Tự ôn trước khi xem lời giải" });
    const ask = async (q: string) => { await input.fill(q); await input.press("Enter"); };
    const button = (name: string) => ui.getByRole("button", { name, exact: true });
    await memory.click();
    await ui.getByLabel("Hồ sơ Coach").fill("Kiểm thử ôn bài");
    await ui.getByLabel("Dự án học").fill("Bản piano");
    await ask("Pattern Seed trong FL Studio để làm gì?");
    await expect(article).toContainText("Randomizer");
    const title = await article.locator("h3").innerText();
    const source = await article.locator("a[href*=image-line]").first().getAttribute("href");
    await article.getByText("Tự đánh giá sau khi luyện", { exact: true }).click();
    await button("Cần tập lại").click();
    await button("Lưu mục tiêu và bài ôn").click();
    await button("Cuộc trò chuyện mới").click();
    await ask("Ngày mai em nên học gì?");
    await expect(panel).toContainText(title);
    await expect(panel).toContainText("Có mẫu A/B");
    await expect(article).toHaveCount(0);
    await panel.screenshot({ path: info.outputPath("practice.png") });
    await button("Đóng bài ôn").click();
    await page.reload();
    await memory.click();
    await ui.getByLabel("Hồ sơ Coach").fill("Kiểm thử ôn bài");
    await ui.getByLabel("Dự án học").fill("Bản piano");
    await button("Mở hồ sơ").click();
    await page.getByLabel("Chọn âm thanh").setInputFiles(fixture(true));
    const schedule = ui.getByText("Lịch ôn · 1 kỹ năng", { exact: true });
    await schedule.click();
    await ui.getByRole("button", { name: /Ôn ngay ·/ }).click();
    await expect(panel).toContainText(title);
    await button("Đối chiếu hướng dẫn").focus();
    await page.keyboard.press("Enter");
    await expect(article.locator("a[href*=image-line]").first()).toHaveAttribute("href", source!);
    await button("Nghe ví dụ A/B").click();
    await expect(article.locator(".listeningComparison")).toBeVisible();
    expect(sizes).toEqual([0, 0, 0]);
    await ui.getByRole("button", { name: /Ôn ngay ·/ }).click();
    await expect(panel).toBeVisible();
    await ui.getByLabel("Dự án học").fill("Một bài khác");
    await expect(panel).toHaveCount(0);
    await expect(schedule).toHaveCount(0);
    expect(errors).toEqual([]);
  });

test("PC review handles catalog loss, retry and a scope switch before loading",
  { tag: "@pc" }, async ({ page, server }) => {
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const panel = coach.getByRole("region", { name: "Tự ôn trước khi xem lời giải" });
    const input = coach.getByLabel("Câu hỏi cho Coach");
    await input.fill("Tạo Pattern mới trong FL Studio");
    await input.press("Enter");
    await coach.getByText("Tự đánh giá sau khi luyện", { exact: true }).click();
    await coach.getByRole("button", { name: "Cần tập lại" }).click();
    await coach.getByText("Lịch ôn · 1 kỹ năng", { exact: true }).click();
    const open = coach.getByRole("button", { name: /Ôn ngay ·/ });
    let calls = 0;
    await page.route("**/study-cards?*", async route => {
      calls++;
      if (calls === 1) return route.fulfill({ json: {} });
      if (calls === 2) return route.fulfill({ json: [] });
      await new Promise(resolve => setTimeout(resolve, 350));
      await route.continue();
    });
    await open.click();
    await panel.getByText("Thử tải lại").click();
    await expect(panel).toContainText("không còn trong thư viện");
    await expect(panel.getByText("Đối chiếu hướng dẫn")).toHaveCount(0);
    await coach.getByRole("button", { name: "Đóng bài ôn" }).click();
    await open.click();
    await expect(panel).toContainText("Đang kiểm tra");
    await coach.getByRole("button", { name: "Cuộc trò chuyện mới" }).click();
    await page.unrouteAll({ behavior: "wait" });
    await expect(panel).toHaveCount(0);
    await expect(coach.locator("article")).toHaveCount(0);
    await open.click();
    await expect(panel.getByText("Đối chiếu hướng dẫn")).toBeVisible();
  });

test("PC compares daily self-assessments without counting same-day retries or sending history @pc",
  async ({ page, server }, info) => {
    test.setTimeout(60000);
    const errors: string[] = [];
    let sent = 0;
    page.on("pageerror", error => errors.push(error.message));
    page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
    page.on("request", req => {
      if (req.url().startsWith("http") && new URL(req.url()).origin !== server.url) errors.push("external");
      if (req.url().includes("/api/v1/mix-coach?")) sent++;
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.clock.setFixedTime(new Date("2026-11-15T08:00:00Z"));
    await page.goto(server.url + "/studio/analyze");
    const ui = page.locator(".mixCoach");
    const input = ui.getByLabel("Câu hỏi cho Coach");
    const article = ui.locator("article");
    const compare = ui.getByRole("button", { name: /So sánh hai ngày ·/ });
    const ask = async (q: string) => { await input.fill(q); await input.press("Enter"); };
    const rate = async (name: string) => {
      await ask("Pattern Seed trong FL Studio để làm gì?");
      await expect(article).toContainText("Randomizer");
      const summary = article.getByText("Tự đánh giá sau khi luyện", { exact: true });
      const button = article.getByRole("button", { name, exact: true });
      if (!(await button.isVisible())) await summary.click();
      await button.click();
      await expect(button).toBeDisabled();
      await ui.getByRole("button", { name: "Cuộc trò chuyện mới" }).click();
    };
    await rate("Cần tập lại");
    await page.clock.setFixedTime(new Date("2026-11-15T08:30:00Z"));
    await rate("Cần tập lại");
    await ui.getByText("Lịch ôn · 1 kỹ năng", { exact: true }).click();
    await expect(compare).toHaveCount(0);
    await page.clock.setFixedTime(new Date("2026-11-16T08:00:00Z"));
    await rate("Cần tập lại");
    await ask("Em thường mắc lỗi nào nhất?");
    await expect(ui).toContainText("2/2 ngày");
    await page.clock.setFixedTime(new Date("2026-11-16T08:30:00Z"));
    await rate("Đã tự kiểm tra");
    await ask("Em thường mắc lỗi nào nhất?");
    await expect(ui).toContainText("Chưa đủ lần tự đánh giá");
    await expect(compare).toBeVisible();
    await compare.press("Enter");
    await expect(ui.locator(".selfComparison")).toContainText("chưa xác nhận mức thành thạo");
    await compare.click();
    await ask("Lịch tự đánh giá thay đổi thế nào?");
    const panel = ui.getByRole("region", { name: "Tự ôn trước khi xem lời giải" });
    const days = panel.getByRole("list", { name: "Hai ngày tự đánh giá gần nhất" });
    await expect(days.getByRole("listitem")).toHaveCount(2);
    await expect(days.getByRole("listitem").first()).toContainText("Cần tập lại");
    await expect(days.getByRole("listitem").last()).toContainText("Đã tự kiểm tra");
    await expect(panel).toContainText("đoạn khác");
    expect(sent).toBe(4);
    expect(errors).toEqual([]);
    await panel.screenshot({ path: info.outputPath("two-days.png") });
  });

for (const exercise of [
  {
    name: "the last exercise in the chosen key", title: "Rê thứ", image: "key-recall.png",
    question: "Em là người mới học. Trong giọng Rê thứ, tại sao dùng A thay cho Am?",
    hidden: "C#", notes: "C# lên D",
  },
  {
    name: "the saved ninth with its own A/B pair", title: "D9", image: "ninth-recall.png",
    question: "Ky hieu d9 thi bam nhung phim nao?", hidden: "F♯", notes: "D – F♯ – A – C – E",
  },
]) {
  test(`PC review rebuilds ${exercise.name} after profile reload @pc`,
    async ({ page, server }, info) => {
      const requests: Array<{ previous: string; question: string; symbol?: string; size: string | null }> = [];
      page.on("request", r => {
        const url = new URL(r.url());
        if (url.pathname !== "/api/v1/mix-coach") return;
        const { previous, question, symbol } = JSON.parse(decodeURIComponent(r.headers()["x-question"]));
        requests.push({ previous, question, symbol, size: url.searchParams.get("size") });
      });
      await page.setViewportSize({ width: 1366, height: 768 });
      await page.goto(server.url + "/studio/analyze");
      const ui = page.locator(".mixCoach");
      const article = ui.locator("article");
      const button = (name: string) => ui.getByRole("button", { name, exact: true });
      async function profile() {
        await ui.getByText(/Ghi nhớ trên máy ·/).click();
        await ui.getByLabel("Hồ sơ Coach").fill("Tự ôn hợp âm");
        await ui.getByLabel("Dự án học").fill("Bài tập FL");
      }
      await profile();
      const input = ui.getByLabel("Câu hỏi cho Coach");
      await input.fill(exercise.question);
      await input.press("Enter");
      await expect(article.locator("h3")).toContainText(exercise.title);
      await article.getByText("Tự đánh giá sau khi luyện", { exact: true }).click();
      await button("Cần tập lại").click();
      await button("Lưu mục tiêu và bài ôn").click();
      await page.reload();
      await profile();
      await button("Mở hồ sơ").click();
      await page.getByLabel("Chọn âm thanh").setInputFiles(fixture(true));
      await ui.getByText("Lịch ôn · 1 kỹ năng", { exact: true }).click();
      await ui.getByRole("button", { name: /Ôn ngay ·/ }).click();
      const panel = ui.getByRole("region", { name: "Tự ôn trước khi xem lời giải" });
      await expect(panel.locator("h3")).toContainText(exercise.title);
      await expect(panel).not.toContainText(exercise.hidden);
      await expect(article).toHaveCount(0);
      await panel.screenshot({ path: info.outputPath(exercise.image) });
      await button("Đối chiếu hướng dẫn").click();
      await expect(article.locator("h3")).toContainText(exercise.title);
      await expect(article).toContainText(exercise.notes);
      await expect(article.locator(".listeningComparison")).toBeVisible();
      expect(requests).toHaveLength(2);
      if (exercise.title === "D9") {
        await expect(button("A · D7")).toBeVisible();
        await expect(button("B · D9")).toBeVisible();
        expect(requests[1]).toEqual({
          previous: expect.stringMatching(/^ref-mt-(howtowritejazzchords|jazzchordbasics)$/),
          question: "Nghe ví dụ A/B", symbol: "D9", size: "0",
        });
      } else {
        expect(requests[1]).toEqual({ previous: "ref-minor-d", question: "ôn kiến thức", size: "0" });
      }
      await ui.getByLabel("Dự án học").fill("Dự án khác");
      await expect(article).toHaveCount(0);
      await expect(ui.getByText("Lịch ôn · 1 kỹ năng", { exact: true })).toHaveCount(0);
    });
}
