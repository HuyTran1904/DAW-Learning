import { expect } from "@playwright/test";
import { test } from "./server";

test(
  "PC study list retries, filters in Vietnamese and opens a verified chapter by keyboard",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    test.setTimeout(60000);
    const faults: string[] = [];
    page.on("pageerror", (e) => faults.push(e.message));
    page.on("request", (r) => {
      if (r.url().startsWith("http") && !r.url().startsWith(server.url + "/"))
        faults.push("external");
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const open = coach.getByRole("button", { name: "Tìm bài học" });
    const modal = page.getByRole("dialog", { name: "Tìm bài học" });
    const search = modal.getByRole("searchbox");
    await page.route("**/api/v1/study-cards*", (route) => route.abort(), { times: 1 });
    await open.click();
    await modal.getByRole("button", { name: "Tải lại danh sách" }).click();
    const topics = modal.getByRole("group", { name: "Nhóm kỹ năng" });
    await expect(topics.getByRole("button")).toHaveCount(13);
    const items = modal.locator(".shelfItems button");
    expect(await items.count()).toBeGreaterThanOrEqual(300);
    await modal.screenshot({ path: info.outputPath("shelf.png") });
    await topics.getByRole("button", { name: /FL Studio và MIDI/ }).click();
    await search.fill("zzzzz");
    await expect(modal.getByText(/Không tìm thấy bài/)).toBeVisible();
    await modal.getByText("Xóa bộ lọc").click();
    await search.fill("lay lai cau dan");
    await expect(items).toHaveCount(1);
    await expect(items).toContainText("Lấy lại câu đàn");
    await modal.screenshot({ path: info.outputPath("filtered.png") });
    const request = page.waitForRequest((r) => r.url().includes("/mix-coach?"));
    await search.press("Enter");
    const sent = await request;
    expect(sent.postDataBuffer()?.length ?? 0).toBe(0);
    expect(JSON.parse(decodeURIComponent(sent.headers()["x-question"])).previous)
      .toBe("ref-fl-score-log");
    await expect(modal).toBeHidden();
    const article = coach.locator("article");
    await expect(article.locator("a[href*='recording_scores.htm']")).toHaveCount(1);
    await expect(article).toContainText("Dump score log");
    await open.click();
    await search.fill("Ableton");
    await expect(items.first()).toBeVisible();
    await search.press("ArrowDown");
    await expect(items.first()).toBeFocused();
    await search.focus();
    await page.keyboard.press("Escape");
    await expect(modal).toBeHidden();
    await expect(open).toBeFocused();
    await expect(article).toContainText("Dump score log");
    const question = coach.getByRole("textbox", { name: "Câu hỏi cho Coach" });
    const next = page.waitForRequest((r) => r.url().includes("/mix-coach?"));
    await question.fill("Sao gộp mono lại mất tiếng?");
    await question.press("Enter");
    expect(JSON.parse(decodeURIComponent((await next).headers()["x-question"])).question)
      .toBe("Sao gộp mono lại mất tiếng?");
    await expect(article).toBeVisible();
    await expect(article.locator("a[href*='recording_scores.htm']")).toHaveCount(0);
    expect(faults).toEqual([]);
  },
);

test(
  "PC each step appears once and a single chapter identifies its teaching evidence",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const ask = coach.getByRole("textbox", { name: "Câu hỏi cho Coach" });
    await ask.fill("Muốn bass hồi lại chậm hơn sau kick thì chỉnh gì trong FL?");
    await ask.press("Enter");
    const article = coach.locator("article");
    await article.getByText("Bài tập và lịch ôn", { exact: true }).click();
    const action = "Dùng kick điều khiển ngược mức bass qua Peak Controller rồi tăng Decay.";
    await expect(article.getByText(action, { exact: true })).toHaveCount(1);
    expect((await article.innerText()).split(action)).toHaveLength(2);
    await expect(article).toContainText("Decay quyết định thời gian trở về Base");
    await expect(article.getByText("Thử lại trên một đoạn khác.", { exact: false })).toBeVisible();
    await expect(article.getByText("Giải thích và cách kiểm tra", { exact: true })).toBeVisible();
    await expect(article.getByRole("button", { name: "Hẹn ôn ngày mai" })).toBeEnabled();
    await article.screenshot({ path: info.outputPath("source-review.png") });
    await ask.fill("Muốn biết bài mình có vấn đề gì");
    await ask.press("Enter");
    await expect(article).toBeVisible();
    await expect(article.getByText("Giải thích và cách kiểm tra", { exact: true })).toHaveCount(0);
  },
);


test(
  "PC lesson search respects ratios, aliases, and repeated numbers",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    await page.setViewportSize({ width: 1280, height: 720 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    await coach.getByRole("button", { name: "Tìm bài học" }).click();
    const shelf = page.getByRole("dialog", { name: "Tìm bài học" });
    const search = shelf.getByRole("searchbox");
    const titles = shelf.locator(".shelfItems strong");
    await search.fill("3+3+2");
    await expect(titles).toHaveText([
      "Gõ nhóm 3+3+2 trong một ô nhịp Jersey club",
      "Viết bass reggaeton từ ba nốt hợp âm với nhóm 3+3+2",
      "Nghe nhóm 3+3+2 khác với chia ba đều",
    ]);
    await search.fill("3+2+3");
    await expect(titles).toHaveCount(0);
    for (const [query, title] of [
      ["vocal punch in", "Giữ cảm giác liền mạch khi thu lại một câu"],
      ["mix tai nghe cho ca si", "Điều chỉnh tương quan giọng và nhạc khi hát"],
      ["lien ba gia", "Nghe nhóm 3+3+2 khác với chia ba đều"],
      ["doi am 2:1", "Đặt nốt lướt vào nửa sau của ô"],
    ]) {
      await search.fill(query);
      await expect(titles).toHaveText([title]);
    }
    await expect(shelf.locator(".shelfItems small")).toContainText("đối âm 2:1");
    await shelf.screenshot({ path: info.outputPath("ratio-search.png") });
    await search.press("Enter");
    await expect(coach.locator("article a[href*='secondSpecies.html']")).toHaveCount(1);
    await expect(coach.getByRole("group", { name: "Nốt của từng bè" })).toBeVisible();
  },
);
