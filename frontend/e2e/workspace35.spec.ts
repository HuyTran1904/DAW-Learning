import { expect } from "@playwright/test";
import { test } from "./server";
import { fixture } from "./coach-flow";

test(
  "PC Coach offers a stock EQ exercise and clears incompatible plugin steps",
  { tag: "@pc" },
  async ({ page, server }) => {
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const article = coach.locator("article");
    const ask = async (question: string) => {
      await coach.getByLabel("Câu hỏi cho Coach").fill(question);
      await coach.getByText("Hỏi Coach", { exact: true }).click();
    };
    await ask("Trong Pro-Q 4 cách dùng Dynamic EQ?");
    await expect(
      article.getByRole("link", { name: /FabFilter.*Pro-Q 4.*Dynamic EQ/ }),
    ).toHaveAttribute(
      "href",
      "https://www.fabfilter.com/help/pro-q/using/dynamic-eq#:~:text=Dynamic%20Range",
    );
    await expect(article).toContainText("Không cần mua plugin");
    await article.getByText("Bài tập và lịch ôn", { exact: true }).click();
    await expect(article.getByText(/EQ có sẵn/).first()).toBeVisible();
    await ask("Pro-Q 3 có Spectral Dynamics không?");
    await expect(article).toContainText("cho Pro-Q 3");
    await expect(article).toContainText("tài liệu cho Pro-Q 4");
    await expect(article.locator("a")).toHaveCount(0);
    await expect(article).not.toContainText("EQ có sẵn");
  },
);

test(
  "PC Coach clears unsupported workstation steps and still teaches meter",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const article = coach.locator("article");
    const ask = async (question: string) => {
      await coach.getByLabel("Câu hỏi cho Coach").fill(question);
      await coach.getByText("Hỏi Coach", { exact: true }).click();
    };
    await ask("Ghi nốt MIDI trong FL Studio");
    await expect(article.locator("a[href*='image-line.com']")).toHaveCount(1);
    await ask("Giải thích đơn giản hơn trong Cubase");
    await expect(article).toContainText("trong Cubase");
    await expect(article).toContainText("nguyên lý chung");
    await expect(article.locator("a")).toHaveCount(0);
    await article.screenshot({ path: info.outputPath("workstation.png") });
    await ask("Vì sao?");
    await expect(article).toContainText("Chưa xác định được");
    await expect(article.locator("a")).toHaveCount(0);
    await ask("Trong Cubase phân biệt nhịp 6/8 và 3/4 ra sao?");
    await expect(article.locator("a[href*='pugetsound.edu']")).toHaveCount(1);
    await expect(article).toContainText("ba cặp hoặc hai nhóm ba");
  },
);

test(
  "Coach workspace PC with recall, self-review and audio drop",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    test.setTimeout(90000);
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text());
    });
    page.on("request", (r) => {
      if (r.url().startsWith("http") && !r.url().startsWith(server.url + "/"))
        errors.push("external");
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const input = coach.getByLabel("Câu hỏi cho Coach");
    const click = (s: string) => coach.getByText(s, { exact: true }).click();
    await expect(input).toBeVisible();
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: info.outputPath("entry.png") });
    expect(
      await input.evaluate((el) => el.getBoundingClientRect().bottom),
    ).toBeLessThan(768);
    expect(
      await input.evaluate((el) => {
        const r = el.getBoundingClientRect();
        return document.elementFromPoint(r.x + 12, r.y + r.height / 2) === el;
      }),
    ).toBeTruthy();
    await input.fill("Dùng Fruity Delay 3");
    await click("Hỏi Coach");
    await expect(coach.locator("article")).toContainText("nhại");
    await click("Giải thích đơn giản hơn");
    await click("Hỏi Coach");
    await expect(coach.locator("article")).toContainText("nhại");
    await expect(coach).toContainText("Lịch sử phiên · 2");
    await click("Tự đánh giá sau khi luyện");
    await click("Cần tập lại");
    await expect(coach).toContainText("Lịch ôn · 1");
    await input.fill("Em thường mắc lỗi nào nhất?");
    await click("Hỏi Coach");
    await expect(coach).toContainText("Chưa đủ lần tự đánh giá");
    await input.fill("Ngày mai em nên học gì?");
    await click("Hỏi Coach");
    await expect(coach).toContainText("hãy ôn Fruity Delay 3");
    await click("Cuộc trò chuyện mới");
    await expect(coach).not.toContainText("Lịch sử phiên");
    await click("Tập trung");
    await expect(coach.getByText(/Ghi nhớ trên máy/)).toBeHidden();
    const transfer = await page.evaluateHandle((encoded) => {
      const dt = new DataTransfer();
      dt.items.add(
        new File(
          [Uint8Array.from(atob(encoded), (c) => c.charCodeAt(0))],
          "studio.wav",
          { type: "audio/wav" },
        ),
      );
      return dt;
    }, fixture(true).buffer.toString("base64"));
    await page
      .locator(".dropAudio")
      .dispatchEvent("drop", { dataTransfer: transfer });
    await expect(coach).toContainText("studio.wav");
    await input.fill("Mono 1.0–2.0");
    await click("Hỏi Coach");
    await coach.getByLabel("Tốc độ nghe").selectOption("0.75");
    await expect(coach).toContainText("1.000–2.000");
    await coach
      .locator("article")
      .screenshot({ path: info.outputPath("analysis.png") });
    expect(errors).toEqual([]);
  },
);

test(
  "PC Coach explains why, simplifies and schedules the same theory topic",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const article = coach.locator("article");
    const click = (s: string) => coach.getByText(s, { exact: true }).click();
    await coach.getByLabel("Câu hỏi cho Coach").fill("gam trưởng");
    await click("Hỏi Coach");
    await expect(article).toContainText("hai bước ngắn");
    await click("Tại sao lại như vậy?");
    await click("Hỏi Coach");
    await expect(article).toContainText("2, 2, 1, 2, 2, 2, 1");
    await article.screenshot({ path: info.outputPath("theory.png") });
    await click("Giải thích đơn giản hơn");
    await click("Hỏi Coach");
    await expect(article).toContainText("hai bước ngắn");
    await click("Ngày mai em nên học gì?");
    await click("Hỏi Coach");
    await expect(article).toContainText("Ôn ngày mai");
    await expect(article.locator("h3")).toHaveText(
      "Ôn ngày mai · Làm sao dựng âm giai trưởng?",
    );
    await click("Bài tập và lịch ôn");
    await expect(article).toContainText("Tự dựng gam từ Sol");
    await click("Hẹn ôn ngày mai");
    await coach.getByText(/Ghi nhớ trên máy ·/).click();
    await expect(coach.getByLabel("Bài ôn và ngày hẹn")).toHaveValue(
      /Tự dựng gam từ Sol/,
    );
    await expect(article.locator("a[href*='TheMajorScale']")).toHaveCount(1);
  },
);
