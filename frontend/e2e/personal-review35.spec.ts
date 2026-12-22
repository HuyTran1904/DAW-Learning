import { expect } from "@playwright/test";
import { fixture } from "./coach-flow";
import { test } from "./server";

test("Coach PC separates plugin instructions, WAV checks and MIDI evidence",
  { tag: "@pc" }, async ({ page, server }, info) => {
    const errors: string[] = [];
    const sizes: number[] = [];
    page.on("pageerror", e => errors.push(e.message));
    page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
    page.on("request", r => {
      if (!r.url().startsWith("http")) return;
      const url = new URL(r.url());
      if (url.origin !== server.url) errors.push("external");
      if (url.pathname === "/api/v1/mix-coach") sizes.push(Number(url.searchParams.get("size")));
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const ui = page.locator(".mixCoach");
    const input = ui.getByLabel("Câu hỏi cho Coach");
    const reply = ui.locator("article");
    const ask = async (text: string) => {
      await input.fill(text);
      await input.press("Enter");
    };
    await ask("Bản thu của em có bị clipping sau khi xuất WAV trong FL Studio không?");
    await expect(reply).toContainText("Chọn bản A");
    const file = fixture(true);
    await page.getByLabel("Chọn âm thanh").setInputFiles(file);
    await ask("Kiểm tra mono file này sau khi quantize trong FL Studio ở 4s");
    await expect(reply).toContainText("4.000–4.500 s");
    await expect(reply).toContainText("triệt tiêu");
    await reply.screenshot({ path: info.outputPath("mono.png") });
    await ask("Hi-hat của em có bị lệch nhịp sau khi quantize không?");
    await expect(reply).toContainText("Nộp MIDI");
    await expect(reply.locator("audio")).toHaveCount(0);
    await ask("Em muốn học dùng PEQ2 để cắt trầm trong FL Studio");
    await expect(reply.locator("a[href*=image-line]").first()).toBeAttached();
    await ask("Trong FL Studio, trượt nội dung clip mà giữ nguyên hai mép");
    await expect(reply).toContainText("Slip");
    expect(sizes).toEqual([0, file.buffer.length, 0, 0, 0]);
    expect(errors).toEqual([]);
  });

test("PC selects export from FL Studio and editing in the destination without changing preferences",
  { tag: "@pc" }, async ({ page, server }, info) => {
    const errors: string[] = [];
    page.on("pageerror", e => errors.push(e.message));
    page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
    page.on("request", r => {
      if (r.url().startsWith("http") && new URL(r.url()).origin !== server.url) errors.push("external");
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const ui = page.locator(".mixCoach");
    const input = ui.getByLabel("Câu hỏi cho Coach");
    const article = ui.locator("article");
    const group = ui.getByRole("group", { name: "Chọn nội dung muốn chuyển từ FL Studio" });
    const ask = async (text: string) => {
      await input.fill(text);
      await input.press("Enter");
    };
    await ask("Em muốn chuyển dự án từ FL Studio sang Ableton Live");
    await expect(group.getByRole("button")).toHaveCount(3);
    await article.screenshot({ path: info.outputPath("transfer.png") });
    const stems = group.getByRole("button", { name: /từng kênh/ });
    await stems.focus();
    await page.keyboard.press("Enter");
    await expect(article).toContainText("Split mixer tracks", { ignoreCase: true });
    await expect(article.locator("a[href*=image-line]").first()).toBeAttached();
    await ask("Em đã xuất WAV từ FL Studio sang Audacity, làm sao giảm tiếng quạt bằng Noise Reduction?");
    await expect(article.locator("a[href*=audacity]").first()).toBeAttached();
    await expect(article.locator("a[href*=image-line]")).toHaveCount(0);
    await ask("Từ Audacity sang FL Studio làm sao dùng Slip Edit?");
    await expect(article.getByRole("button", { name: "Nghe ví dụ A/B" })).toBeVisible();
    await expect(ui.getByRole("combobox", { name: "DAW chính", exact: true })).toHaveValue("FL Studio");
    expect(errors).toEqual([]);
  });
