import { expect } from "@playwright/test";
import { test } from "./server";

test(
  "PC review history with two measured MIDI takes, different dates and scoped storage",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("request", (r) => {
      if (r.url().startsWith("http") && !r.url().startsWith(server.url + "/"))
        errors.push("external");
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.clock.setFixedTime(new Date("2026-12-10T09:00:00+07:00"));
    await page.goto(server.url + "/progress");
    await page.getByRole("link", { name: /Nhật ký bài nộp Coach/ }).click();
    const ui = page.locator(".mixCoach");
    const click = (s: string) => ui.getByText(s, { exact: true }).click();
    const identify = async () => {
      await ui.getByLabel("Hồ sơ Coach").fill("Lan");
      await ui.getByLabel("Dự án học").fill("Piano");
    };
    const measure = async (offset: number) => {
      const buffer = Buffer.from(
        "4d546864000000060000000101e04d54726b00000015189024530c8024008e749024530c80240000ff2f00",
        "hex",
      );
      buffer[22] = offset;
      await ui
        .getByLabel("Bài MIDI")
        .setInputFiles({ name: "private.mid", mimeType: "audio/midi", buffer });
      await click("Kiểm tra bài");
      await click("Ghi lần đo vào nhật ký");
    };
    await identify();
    await ui.getByText(/Nộp bài · MIDI/).click();
    await measure(24);
    const storage = () =>
      page.evaluate(() => localStorage.getItem('daw-coach-v1/["Lan","Piano"]'));
    expect(await storage()).toBeNull();
    await expect(
      ui.locator(".measureCard").filter({ hasText: /So với \d/ }),
    ).toHaveCount(0);
    await click("Lưu mục tiêu và bài ôn");
    const saved = JSON.parse((await storage())!);
    expect(saved.submissions[0].value).toBe(25);
    expect(JSON.stringify(saved)).not.toMatch(
      /private\.mid|base64|hits|clips|chords/,
    );
    await page.clock.setFixedTime(new Date("2026-12-11T09:00:00+07:00"));
    await page.reload();
    await identify();
    await click("Mở hồ sơ");
    await ui.getByText(/Nộp bài · MIDI/).click();
    await measure(12);
    await expect(ui.locator("article .measureCard")).toContainText(
      "25 ms → 12.5 ms",
    );
    await ui.getByText(/Nhật ký bài nộp · 2/).click();
    const book = ui.locator(".reviewBook");
    await expect(book).toContainText("2 ngày luyện");
    await expect(book.getByRole("link")).toHaveAttribute("href", /learn\//);
    await book
      .getByLabel("Điều nghe được")
      .first()
      .fill("Nhịp hai sát click hơn");
    await click("Hẹn luyện lại ngày mai");
    await expect(ui.getByLabel("Bài ôn và ngày hẹn")).toHaveValue(
      /12\/12\/2026/,
    );
    await click("Lưu mục tiêu và bài ôn");
    await ui
      .getByLabel("Câu hỏi cho Coach")
      .fill("Nhịp của em có tiến bộ không?");
    await click("Hỏi Coach");
    await expect(ui).toContainText("Ngày 10/12/2026 đo được 25 ms.");
    await book.evaluate((el) => (el.scrollTop = 0));
    await book.screenshot({ path: info.outputPath("journal.png") });
    await ui.getByLabel("Dự án học").fill("Khác");
    await expect(book).toHaveCount(0);
    await click("Mở hồ sơ");
    await expect(book).toHaveCount(0);
    await identify();
    await click("Mở hồ sơ");
    await ui.getByText(/Nhật ký bài nộp · 2/).click();
    await expect(book.getByLabel("Điều nghe được").first()).toHaveValue(
      "Nhịp hai sát click hơn",
    );
    await book
      .getByRole("button", { name: /Bỏ lần đo/ })
      .first()
      .click();
    await expect(book).toContainText("1 ngày luyện");
    await click("Xóa dữ liệu dự án");
    expect(await storage()).toBeNull();
    await expect(book).toHaveCount(0);
    expect(errors).toEqual([]);
  },
);
