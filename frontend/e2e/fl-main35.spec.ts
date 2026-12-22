import { expect } from "@playwright/test";
import { test } from "./server";

test("PC Studio starts in FL, respects explicit choices and restores a project's DAW", { tag: "@pc" },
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
    const editor = coach.getByRole("combobox", { name: "DAW chính", exact: true });
    const input = coach.getByLabel("Câu hỏi cho Coach");
    const article = coach.locator("article");
    const shelf = page.getByRole("dialog", { name: "Tìm bài học" });
    const items = shelf.locator(".shelfItems button");
    const ask = async (text: string, expected: string, daw = "FL Studio") => {
      await input.fill(text);
      const pending = page.waitForResponse((r) => r.url().includes("/mix-coach?"));
      await input.press("Enter");
      const response = await pending;
      expect(JSON.parse(decodeURIComponent(response.request().headers()["x-question"])).daw).toBe(daw);
      expect((await response.json()).topic).toBe("ref-" + expected);
      await expect(article).toBeVisible();
    };
    await expect(editor).toHaveValue("FL Studio");
    await coach.getByText("Tìm bài học", { exact: true }).click();
    await expect(items.first().locator("b")).toHaveText("FL Studio");
    const total = await items.count();
    const only = shelf.getByRole("button", { name: /Chỉ FL Studio/ });
    await only.click();
    expect(await items.count()).toBeGreaterThan(100);
    expect(await items.count()).toBeLessThan(total);
    expect(await items.locator("b").allTextContents()).toEqual(Array(await items.count()).fill("FL Studio"));
    await shelf.screenshot({ path: info.outputPath("fl-library.png") });
    await shelf.getByRole("searchbox").fill("Ableton");
    await expect(items.locator("strong")).toHaveCount(0);
    await shelf.getByText("Xóa bộ lọc").click();
    await expect(items).toHaveCount(total);
    await shelf.getByRole("searchbox").fill("Ableton Live");
    await expect(items.first().locator("b")).toHaveText("Ableton Live");
    await page.keyboard.press("Escape");
    const phrase = "Chèn một tiếng gõ nhẹ ngay trước snare";
    await ask(phrase, "fl-flam");
    await expect(article.locator("a[href*='image-line.com']")).toHaveCount(1);
    await coach.evaluate((el) => el.scrollIntoView({ block: "start" }));
    await page.screenshot({ path: info.outputPath("fl-main.png") });
    await ask(phrase + " trong Ableton", "live-midi-ornament");
    await coach.getByText(/Ghi nhớ trên máy ·/).click();
    await coach.getByLabel("Hồ sơ Coach").fill("Tập trống");
    const project = coach.getByLabel("Dự án học");
    await project.fill("Buổi 1");
    await editor.selectOption("Ableton Live");
    await coach.getByText("Lưu mục tiêu và bài ôn").click();
    await ask(phrase, "live-midi-ornament", "Ableton Live");
    await project.fill("Buổi 2");
    await expect(editor).toHaveValue("FL Studio");
    await project.fill("Buổi 1");
    await coach.getByText("Mở hồ sơ", { exact: true }).click();
    await expect(editor).toHaveValue("Ableton Live");
    await editor.selectOption("FL Studio");
    await ask("Cắt một nốt dài thành nhiều nốt ngắn", "fl-chopper");
    expect(faults).toEqual([]);
  },
);
