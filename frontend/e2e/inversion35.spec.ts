import { expect } from "@playwright/test";
import { test } from "./server";

test(
  "PC written chord examples play locally and never become file markers",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    test.setTimeout(60000);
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
    const answer = coach.locator("article");
    const ask = async () => {
      const request = page.waitForRequest((r) =>
        r.url().includes("/mix-coach?"),
      );
      await coach
        .getByRole("button", { name: "Hỏi Coach", exact: true })
        .click();
      return JSON.parse(
        decodeURIComponent((await request).headers()["x-question"]),
      );
    };
    await coach
      .getByLabel("Câu hỏi cho Coach")
      .fill("Hợp âm C/E và C/G khác gì?");
    await ask();
    await expect(answer).toContainText("Âm minh họa từ ký hiệu");
    await expect(answer).not.toContainText("Nghe tại mốc");
    const click = (name: string) =>
      answer.getByRole("button", { name, exact: true }).click();
    const slider = coach.getByLabel("Vị trí trong đoạn nghe");
    await coach.getByLabel("Lặp đoạn", { exact: true }).check();
    await click("C · Thế gốc");
    await expect
      .poll(async () => Number(await slider.inputValue()))
      .toBeGreaterThan(0.1);
    await click("C/E · Bass E");
    await expect(coach).toContainText("Đang nghe C/E");
    await click("C/G · Bass G");
    await expect(coach).toContainText("Đang nghe C/G");
    await answer.screenshot({ path: info.outputPath("chords.png") });
    await click("Dừng nghe");
    await expect(slider).toHaveValue("0");
    await click("Tại sao lại như vậy?");
    const follow = await ask();
    expect(follow.marker).toEqual([]);
    await expect(answer).toContainText("C/E");
    await click("C/E · Bass E");
    await expect(coach).toContainText("Đang nghe C/E");
    await coach.getByLabel("Câu hỏi cho Coach").fill("Edison ghi âm");
    await ask();
    await expect(answer).toContainText("Edison");
    await expect(slider).toHaveCount(0);
    expect(errors).toEqual([]);
  },
);
