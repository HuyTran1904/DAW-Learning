import { expect } from "@playwright/test";
import { test } from "./server";

test("FL editing PC compares a shared beat, then clears both timelines for blind listening",
  { tag: "@pc" }, async ({ page, server }, info) => {
    test.setTimeout(60000);
    await page.setViewportSize({ width: 1366, height: 768 });
    const errors: string[] = [];
    page.on("pageerror", e => errors.push(e.message));
    page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
    page.on("request", r => {
      if (r.url().startsWith("http") && !r.url().startsWith(server.url + "/")) errors.push("external");
    });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const panel = coach.locator(".listeningComparison");
    const ask = async (q: string) => {
      const input = coach.getByLabel("Câu hỏi cho Coach");
      await input.fill(q);
      await input.press("Enter");
      await coach.getByRole("button", { name: "Nghe ví dụ A/B" }).click();
    };
    await ask("Muốn đổi nhịp của một lát trong loop bằng Piano roll");
    const dual = panel.getByRole("checkbox", { name: "So sánh từng phách" });
    await dual.check();
    const row = (name: string) => panel.getByRole("group", { name: "Nghe bản " + name + " từ phách" });
    await expect(row("A").getByRole("button")).toHaveCount(4);
    const late = row("B").getByRole("button", { name: /Phách 4 · sau mốc 125 ms/ });
    await panel.getByLabel("Tốc độ nghe").selectOption("0.5");
    await late.focus();
    await late.press("Enter");
    await expect(panel.getByRole("button", { name: "B · Cú cuối trễ" })).toHaveAttribute("aria-pressed", "true");
    const position = panel.getByLabel("Vị trí trong đoạn nghe");
    await expect.poll(async () => Number(await position.inputValue())).toBeGreaterThan(2.25);
    await expect(row("A").locator("[aria-current=step]")).toHaveText("4");
    await expect(late).toHaveAttribute("aria-current", "step");
    await row("A").getByRole("button").nth(1).click();
    await expect(panel.getByRole("button", { name: "A · Cú cuối đúng phách" })).toHaveAttribute("aria-pressed", "true");
    await expect.poll(async () => Number(await position.inputValue())).toBeLessThan(2);
    await page.keyboard.press("Escape");
    await expect(position).toHaveValue("0");
    await panel.screenshot({ path: info.outputPath("slice-compare.png") });
    await panel.getByLabel("Hiện sơ đồ nhịp").uncheck();
    await expect(row("B")).toHaveCount(0);
    await panel.getByRole("button", { name: "Thử nghe giấu đáp án" }).click();
    await expect(dual).toHaveCount(0);
    await expect(panel.locator(".rhythmTrack")).toHaveCount(0);
    await expect(panel).not.toContainText("125 ms");
    await panel.getByRole("button", { name: "Về nghe có hướng dẫn" }).click();
    await expect(dual).not.toBeChecked();
    await coach.getByRole("button", { name: "Cuộc trò chuyện mới" }).click();
    await ask("Kênh trống chỉ có bốn bước làm sao cho chạy hết pattern dài?");
    await dual.check();
    await expect(row("A").locator("i")).toHaveCount(5);
    await expect(row("B").locator("i")).toHaveCount(8);
    await expect(row("A").getByRole("button").first()).toHaveAccessibleName(/147 Hz.*735 Hz/);
    await panel.screenshot({ path: info.outputPath("loop-compare.png") });
    expect(await panel.evaluate(el => el.scrollWidth <= el.clientWidth)).toBeTruthy();
    expect(errors).toEqual([]);
  });


test("PC Coach resolves two named editors without overwriting the main DAW",
  { tag: "@pc" }, async ({ page, server }) => {
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const input = coach.getByLabel("Câu hỏi cho Coach");
    const prompt = "Dùng FL Studio và Audacity, trượt nội dung clip mà giữ nguyên hai mép thế nào?";
    await input.fill(prompt);
    await input.press("Enter");
    const group = coach.getByRole("group", { name: "Chọn phần mềm cho câu này" });
    await expect(group.getByRole("button")).toHaveCount(2);
    await group.getByRole("button", { name: "Audacity" }).click();
    await expect(group).toHaveCount(0);
    await expect(input).toHaveValue(prompt);
    await expect(coach.getByRole("combobox", { name: "DAW chính", exact: true })).toHaveValue("FL Studio");
    await expect(coach.locator("article")).toBeVisible();
    await expect(coach.locator("article a[href*=image-line]")).toHaveCount(0);
    await input.press("Enter");
    await group.getByRole("button", { name: "FL Studio" }).click();
    await expect(coach.getByRole("button", { name: "Nghe ví dụ A/B" })).toBeVisible();
    await expect(coach.locator("article a[href*=image-line]").first()).toBeAttached();
    await expect(input).toHaveValue(prompt);
    await expect(coach.getByRole("combobox", { name: "DAW chính", exact: true })).toHaveValue("FL Studio");
    await coach.getByRole("button", { name: "Nghe ví dụ A/B" }).click();
    await expect(coach.getByRole("button", { name: "B · Trượt một tiếng" })).toBeVisible();
  });


test("PC loops only one beat and keeps absolute time when switching or disabling the loop",
  { tag: "@pc" }, async ({ page, server }) => {
    test.setTimeout(60000);
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const input = coach.getByLabel("Câu hỏi cho Coach");
    await input.fill("Nối hai nốt cùng hàng để nghe liền một tiếng");
    await input.press("Enter");
    await coach.getByRole("button", { name: "Nghe ví dụ A/B" }).click();
    const panel = coach.locator(".listeningComparison");
    await panel.getByLabel("So sánh từng phách").check();
    const solo = panel.getByLabel("Lặp riêng phách");
    const time = panel.getByLabel("Vị trí trong đoạn nghe");
    const cursor = async () => Number(await time.inputValue());
    await solo.check();
    await expect(panel.getByLabel("Lặp đoạn", { exact: true })).toBeDisabled();
    const row = (name: string) => panel.getByRole("group", { name: "Nghe bản " + name + " từ phách" });
    await row("B").getByRole("button").nth(1).click();
    await expect(row("B").getByRole("button").nth(1)).toHaveAccessibleName(/Ngân từ phách trước/);
    await expect.poll(cursor).toBeGreaterThan(.86);
    const samples = await time.evaluate(async el => {
      const positions: number[] = [];
      const start = performance.now();
      while (performance.now() - start < 2250) {
        await new Promise(resolve => requestAnimationFrame(resolve));
        positions.push(Number((el as HTMLInputElement).value));
      }
      return positions;
    });
    expect(Math.min(...samples)).toBeGreaterThanOrEqual(.75);
    expect(Math.max(...samples)).toBeLessThan(1.5);
    expect(samples.filter((t, i) => i && t < samples[i-1] - .25).length).toBeGreaterThanOrEqual(2);
    await panel.getByRole("button", { name: "A · Đánh lại nốt La" }).click();
    await expect.poll(cursor).toBeGreaterThanOrEqual(.75);
    await row("A").getByRole("button").nth(2).click();
    await expect.poll(cursor).toBeGreaterThan(1.6);
    await panel.getByLabel("Tốc độ nghe").selectOption("0.5");
    await solo.uncheck();
    await expect(panel.getByLabel("Lặp đoạn", { exact: true })).toBeEnabled();
    expect(await cursor()).toBeGreaterThanOrEqual(1.5);
    await expect.poll(cursor).toBeGreaterThan(2.25);
    await page.keyboard.press("Escape");
    await expect(time).toHaveValue("0");
    await panel.getByRole("button", { name: "Thử nghe giấu đáp án" }).click();
    await expect(solo).toHaveCount(0);
  });
