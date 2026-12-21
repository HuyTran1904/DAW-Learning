import { expect } from "@playwright/test";
import { test } from "./server";

test(
  "PC Coach plays the selected rhythm, seeks by step and clears the grid on a topic change",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    test.setTimeout(90000);
    const faults: string[] = [];
    page.on("pageerror", (e) => faults.push(e.message));
    page.on("console", (m) => {
      if (m.type() === "error") faults.push(m.text());
    });
    page.on("request", (r) => {
      if (r.url().startsWith("http") && !r.url().startsWith(server.url + "/"))
        faults.push("external");
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const article = coach.locator("article");
    const ask = async (text: string) => {
      await coach.getByLabel("Câu hỏi cho Coach").fill(text);
      await coach.getByText("Hỏi Coach", { exact: true }).click();
    };
    const click = (name: string) =>
      article.getByRole("button", { name, exact: true }).click();
    const steps = article.locator(".beatSteps button");
    const slider = coach.getByLabel("Vị trí trong đoạn nghe");
    await ask("Phân biệt nhịp 3/4 và 6/8");
    await expect(steps).toHaveCount(12);
    await expect(article).not.toContainText("Nghe tại mốc");
    await steps.nth(6).focus();
    await page.keyboard.press("Enter");
    await expect(slider).toHaveValue("1.5");
    await expect(steps.nth(6)).toHaveAttribute("aria-current", "step");
    await coach.getByLabel("Tốc độ nghe").selectOption("0.5");
    await coach.getByLabel("Lặp đoạn", { exact: true }).check();
    await click("6/8 · Hai nhóm ba");
    await expect(steps.nth(3)).toHaveAccessibleName(/điểm nhấn/);
    await expect(steps.nth(2)).not.toHaveAccessibleName(/điểm nhấn/);
    await expect.poll(async () => Number(await slider.inputValue())).toBeGreaterThan(1.7);
    await steps.last().click();
    await expect.poll(async () => Number(await slider.inputValue())).toBeLessThan(1);
    await click("3/4 · Ba nhóm đôi");
    await expect(steps.nth(2)).toHaveAccessibleName(/điểm nhấn/);
    await click("Dừng nghe");
    await expect(slider).toHaveValue("0");
    await article.screenshot({ path: info.outputPath("meter.png") });
    await coach.getByLabel("Hiện lưới nhịp").uncheck();
    await expect(steps).toHaveCount(0);
    await click("6/8 · Hai nhóm ba");
    await expect(coach).toContainText("Đang nghe 6/8");
    await coach.getByLabel("Hiện lưới nhịp").check();
    await ask("Cho em một ví dụ dễ hiểu về nhịp skank");
    await expect(steps).toHaveCount(16);
    await click("Giữa hai phách");
    await expect(steps.nth(2)).toHaveAccessibleName(/điểm nhấn/);
    await expect(coach).toContainText("Đang nghe Giữa hai phách");
    await page.keyboard.press("Escape");
    await expect(coach).toContainText("Đã dừng");
    await article.screenshot({ path: info.outputPath("skank.png") });
    expect(await article.evaluate((el) => el.scrollWidth <= el.clientWidth)).toBeTruthy();
    await ask("Gam trưởng");
    await expect(article).toContainText("hai bước ngắn");
    await expect(article.locator(".coachPlayer")).toHaveCount(0);
    expect(faults).toEqual([]);
  },
);


test(
  "PC compares 3+3+2 with an even triplet on a shared clock",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    await page.setViewportSize({ width: 1280, height: 720 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const ask = coach.getByLabel("Câu hỏi cho Coach");
    await ask.fill("Cách gõ liên ba giả trên lưới tám bước");
    await ask.press("Enter");
    const article = coach.locator("article");
    const grid = article.getByRole("group", { name: "Các bước của mẫu nhịp" });
    const steps = grid.getByRole("button");
    await expect(steps).toHaveCount(24);
    await expect(article).toContainText("khoảng cuối ngắn hơn");
    await expect(article.locator("a[href*='syncopation.html']")).toHaveCount(1);
    await expect(grid.getByRole("button", { name: /tiếng trầm/ })).toHaveCount(8);
    await expect(steps.nth(18)).toHaveAccessibleName(/điểm nhấn/);
    await steps.nth(18).press("Enter");
    await expect(coach.getByLabel("Vị trí trong đoạn nghe")).toHaveValue("2.25");
    const controls = article.locator(".coachPlayer");
    expect(await controls.evaluate((el) => el.scrollWidth <= el.clientWidth)).toBeTruthy();
    await controls.screenshot({ path: info.outputPath("syncopation.png") });
    await coach.getByLabel("Lặp đoạn", { exact: true }).check();
    await article.getByRole("button", { name: "Liên ba đều" }).click();
    await expect(steps.nth(16)).toHaveAccessibleName(/điểm nhấn/);
    await expect(steps.nth(18)).not.toHaveAccessibleName(/điểm nhấn/);
    await expect(coach).toContainText("Đang nghe Liên ba đều");
    await article.getByRole("button", { name: "Nhóm 3 + 3 + 2" }).click();
    await expect(coach).toContainText("Đang nghe Nhóm 3 + 3 + 2");
    await page.keyboard.press("Escape");
    await expect(coach).toContainText("Đã dừng");
    await ask.fill("Trong compound sentence làm sao tránh cảm giác lặp suốt mười sáu ô?");
    await ask.press("Enter");
    await expect(article.locator("a[href*='compoundSentence.html']")).toHaveCount(1);
    await expect(grid).toHaveCount(0);
  },
);
