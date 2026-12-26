import { expect } from "@playwright/test";
import { test } from "./server";

test(
  "PC Coach ear comparisons use the played sample, hide visual cues and reset on a new lesson",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    test.setTimeout(60000);
    await page.setViewportSize({ width: 1280, height: 720 });
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("request", (req) => {
      if (req.url().startsWith("http") && !req.url().startsWith(server.url + "/"))
        errors.push("external");
    });
    // Observe actual media without replacing playback or forcing the secret.
    await page.addInitScript(() => {
      const play = HTMLMediaElement.prototype.play;
      const heard: Array<[string, number]> = [];
      Object.assign(window, { heard });
      HTMLMediaElement.prototype.play = function () {
        if (this.src.startsWith("data:audio/wav")) heard.push([this.src, this.volume]);
        return play.call(this);
      };
    });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const ask = coach.getByLabel("Câu hỏi cho Coach");
    const article = coach.locator("article");
    const button = (name: string) => article.getByRole("button", { name, exact: true });
    await ask.fill("Làm sao nghe ra nhiễu hồng khác nhiễu trắng?");
    await ask.press("Enter");
    await button("Nghe ví dụ A/B").click();
    await expect(button("B · Nhiễu hồng")).toBeVisible();
    await button("Thử nghe giấu đáp án").click();
    await expect(button("Mẫu A")).toBeFocused();
    const choice = article.locator(".listeningChoice");
    const comparison = article.locator(".listeningComparison");
    await expect(comparison.getByRole("img")).toHaveCount(0);
    await expect(comparison).not.toContainText("Hệ số nghe");
    await expect(comparison).not.toContainText("Nhiễu hồng");
    await expect(button("X giống A")).toBeDisabled();
    await article.getByLabel("Lặp đoạn", { exact: true }).check();
    for (const [clip, left] of [["Mẫu A", "thêm B, X"], ["Mẫu B", "thêm X"], ["Âm X", "Đã phát đủ"]]) {
      await button(clip).click();
      await expect(choice).toContainText(left);
    }
    const correct = await page.evaluate(() => {
      const { heard } = window as Window & { heard?: Array<[string, number]> };
      if (heard?.length !== 3 || heard[0][0] === heard[1][0]) throw Error("Missing pair");
      return heard.slice(0, 2).findIndex(([s, v]) => s === heard[2][0] && v === heard[2][1]);
    });
    expect([0, 1]).toContain(correct);
    await button("Dừng nghe").click();
    await expect(button("X giống A")).toBeEnabled();
    await comparison.screenshot({ path: info.outputPath("blind.png") });
    await button("X giống A").click();
    await expect(choice).toContainText(correct === 0 ? "Đúng rồi. X là A" : "Thử nghe lại nhé. X là B");
    await expect(button("X giống B")).toBeDisabled();
    await comparison.screenshot({ path: info.outputPath("answer.png") });
    await expect(button("Thử lượt khác")).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(button("Mẫu A")).toBeFocused();
    await expect(button("X giống A")).toBeDisabled();
    await expect(choice).toContainText("A, B, X");
    await button("Về nghe có hướng dẫn").click();
    await expect(button("B · Nhiễu hồng")).toBeVisible();
    await expect(comparison.getByRole("img")).toHaveCount(1);
    await button("Thử nghe giấu đáp án").click();
    await button("Âm X").click();
    await expect(coach).toContainText("Đang nghe Âm X");
    await ask.fill("Đối âm 2:1 là gì?");
    await ask.press("Enter");
    await expect(button("A · Hai bè")).toBeVisible();
    await expect(comparison).toHaveCount(0);
    expect(errors).toEqual([]);
  },
);

test(
  "PC Coach plays the requested beat frequency and retains the tones only on follow-up",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    test.setTimeout(60000);
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const input = coach.getByLabel("Câu hỏi cho Coach");
    const article = coach.locator("article");
    const button = (name: string) => article.getByRole("button", { name, exact: true });
    await input.fill("Hai âm 440 và 443 Hz phát chung có mấy nhịp phồng?");
    await input.press("Enter");
    await expect(article).toContainText("443 − 440 = 3 Hz");
    await expect(article).toContainText("333 ms");
    await expect(article.locator(".sourceNote")).toContainText("Thử thêm");
    await expect(article.locator(".sourceNote")).toBeVisible();
    const note = await article.locator(".sourceNote").boundingBox();
    expect(note?.height).toBeLessThan(80);
    await button("B · 440 và 443 Hz").click();
    await expect(coach).toContainText("Đang nghe B · 440 và 443 Hz");
    const slider = coach.getByLabel("Vị trí trong đoạn nghe");
    await expect.poll(async () => Number(await slider.inputValue())).toBeGreaterThan(0.1);
    await page.keyboard.press("Escape");
    await expect(slider).toHaveValue("0");
    await article.screenshot({ path: info.outputPath("beats.png") });
    await button("Tại sao lại như vậy?").click();
    await coach.getByRole("button", { name: "Hỏi Coach", exact: true }).click();
    await expect(article).toContainText("độ lệch pha");
    await expect(button("B · 440 và 443 Hz")).toBeVisible();
    await input.fill("Hai nốt 300 Hz và 300,5 Hz tạo phách gì?");
    await input.press("Enter");
    await expect(article).toContainText("300,5 − 300 = 0,5 Hz");
    await expect(article).toContainText("2000 ms");
    await expect(button("B · 440 và 443 Hz")).toHaveCount(0);
    await button("B · 300 và 300,5 Hz").click();
    await expect(coach).toContainText("Đang nghe B · 300 và 300,5 Hz");
  },
);

test("PC keeps the named minor key through playback and follow-up without exposing the blind sample @pc",
  async ({ page, server }, info) => {
    const errors: string[] = [];
    page.on("pageerror", e => errors.push(e.message));
    page.on("request", req => {
      if (req.url().startsWith("http") && new URL(req.url()).origin !== server.url) errors.push("external");
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const input = coach.getByLabel("Câu hỏi cho Coach");
    const article = coach.locator("article");
    const panel = article.locator(".listeningComparison");
    const ask = async (question: string) => {
      await input.fill(question);
      await input.press("Enter");
    };
    await ask("Trong giọng Rê thứ, tại sao dùng hợp âm A thay cho Am?");
    await expect(article.locator("h3")).toContainText("Rê thứ");
    await expect(article).toContainText("C#");
    await expect(article.locator(".sourceNote")).toContainText("Ví dụ gốc trong bài học");
    await expect(article.locator(".sourceNote")).toContainText("La thứ");
    await expect(article).toContainText("C# lên D");
    await expect(article).toContainText("Trong Piano roll, đặt A, C, E cùng lúc rồi về Dm");
    await expect(panel).toBeVisible();
    await panel.getByLabel("Hiện nốt và hợp âm").check();
    await panel.getByRole("button", { name: "Ô 2 · Dm" }).click();
    await panel.getByRole("button", { name: "B · A → Dm", exact: true }).click();
    await expect(panel.getByRole("button", { name: "Ô 1 · A", exact: true })).toBeVisible();
    await article.screenshot({ path: info.outputPath("minor.png") });
    await panel.getByRole("button", { name: "Thử nghe giấu đáp án" }).click();
    await expect(panel).not.toContainText("Dm");
    await expect(panel.locator(".harmonySteps")).toHaveCount(0);
    await expect(panel.getByRole("button", { name: "X giống A" })).toBeDisabled();
    await ask("Tại sao lại như vậy?");
    await expect(article).toContainText("âm dẫn");
    await expect(article.locator("h3")).toContainText("Rê thứ");
    await expect(panel.getByRole("button", { name: "Thử nghe giấu đáp án" })).toBeVisible();
    expect(errors).toEqual([]);
  });

test("PC ninth follows the requested root through explanation and blind listening @pc",
  async ({ page, server }, info) => {
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const ui = page.locator(".mixCoach");
    const input = ui.getByLabel("Câu hỏi cho Coach");
    const answer = ui.locator("article");
    const button = (name: string) => answer.getByRole("button", { name, exact: true });
    await input.fill("Ky hieu d9 thi bam nhung phim nao?");
    await input.press("Enter");
    await expect(answer).toContainText("D – F♯ – A – C – E");
    await expect(answer.locator("h3")).toContainText("D9");
    await button("Tại sao lại như vậy?").click();
    await expect(input).toHaveValue("Tại sao lại như vậy?");
    await input.press("Enter");
    await expect(answer).toContainText("D – F♯ – A – C – E");
    await button("Nghe ví dụ A/B").click();
    await expect(button("A · D7")).toBeVisible();
    await expect(button("B · D9")).toBeVisible();
    await button("B · D9").click();
    await expect(answer).not.toContainText("G9");
    await answer.screenshot({ path: info.outputPath("d9-chord.png") });
    await button("Thử nghe giấu đáp án").click();
    await expect(answer.locator(".listeningComparison")).not.toContainText("D9");
    await expect(button("Mẫu A")).toBeFocused();
    await input.fill("Cách xuất từng kênh Mixer thành WAV riêng trong FL");
    await input.press("Enter");
    await expect(answer).toContainText("Split mixer tracks");
    await expect(answer.locator(".listeningComparison")).toHaveCount(0);
  });
