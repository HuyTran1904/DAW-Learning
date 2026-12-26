import { expect } from "@playwright/test";
import { test } from "./server";

test(
  "PC Coach distinguishes a new recording from a missed take across short replies",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    const faults: string[] = [];
    page.on("pageerror", (e) => faults.push(e.message));
    page.on("request", (r) => {
      if (r.url().startsWith("http") && !r.url().startsWith(server.url + "/"))
        faults.push("external");
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const article = coach.locator("article");
    const choices = article.getByRole("group", { name: "Chọn nội dung cần ghi" });
    const input = coach.getByLabel("Câu hỏi cho Coach");
    const ask = async (text: string) => {
      await input.fill(text);
      await coach.getByText("Hỏi Coach", { exact: true }).click();
    };
    await ask("Em muốn ghi trong FL");
    await expect(choices.getByRole("button")).toHaveCount(3);
    await expect(article.locator("a")).toHaveCount(0);
    await article.screenshot({ path: info.outputPath("choose.png") });
    await choices.getByRole("button", { name: "Chuyển động núm" }).press("Enter");
    await expect(article.locator("a[href*='recording_automation.htm']")).toHaveCount(1);
    await expect(input).toHaveValue("Chuyển động núm");
    await ask("Quên nhấn Record trong FL");
    await expect(choices.getByRole("button")).toHaveCount(2);
    const pending = page.waitForRequest((r) => r.url().includes("/mix-coach?"));
    await choices.getByRole("button", { name: "Âm thanh từ micro" }).click();
    expect((await pending).postDataBuffer()?.length ?? 0).toBe(0);
    await expect(article).toContainText("Chưa có bằng chứng âm thanh đã được ghi");
    await expect(article.locator("a")).toHaveCount(0);
    await expect(choices).toHaveCount(0);
    await ask("Quên bấm Record trong FL");
    await expect(choices).toBeVisible();
    await ask("Nốt MIDI");
    await expect(article).toContainText("Dump score log");
    await expect(article.locator("a[href*='recording_scores.htm']")).toHaveCount(1);
    await ask("Quên bấm Record trong FL");
    await expect(choices).toBeVisible();
    await coach.getByRole("button", { name: "Cuộc trò chuyện mới" }).click();
    await ask("Nốt MIDI");
    await expect(article).toBeVisible();
    await expect(article).not.toContainText("Dump score log");
    expect(faults).toEqual([]);
  },
);

test("PC separates trying MIDI Out from recording notes and recalling a step roll @pc", async ({ page, server }) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto(server.url + "/studio/analyze");
  const coach = page.locator(".mixCoach");
  const input = coach.getByLabel("Câu hỏi cho Coach");
  const answer = coach.locator("article");
  for (const [question, section, manual] of [
    ["Tôi muốn thử cổng MIDI Out trong FL Studio", "MIDI Out · Port", "MIDI%20Out.htm"],
    ["Em muốn thử thu MIDI", "Note recording filter", "recording_scores.htm"],
    ["Muốn tạo cú dồn ngắn trước phách mạnh thì làm thế nào?", "Step retrigger · Rep", "channelrack.htm"],
  ]) {
    await input.fill(question);
    await input.press("Enter");
    const citation = answer.locator("a");
    await expect(citation).toHaveCount(1);
    await expect(citation).toContainText(section);
    await expect(citation).toHaveAttribute("href", new RegExp(manual.replace(".", "[.]") + "#"));
  }
  await expect(answer.getByRole("button", { name: "Nghe ví dụ A/B" })).toBeVisible();
});

test("PC asks a FL Studio question with an attached WAV then measures exactly the requested time @pc",
  async ({ page, server }, info) => {
    const { fixture } = await import("./coach-flow");
    // Edge omits Blob sizes from Playwright's request body. Observe the
    // actual Blob passed to fetch and forward the original request unchanged.
    await page.addInitScript(() => {
      const send = window.fetch;
      const sizes: number[] = [];
      Object.assign(window, { coachPayloads: sizes });
      window.fetch = function(input, init) {
        if (String(input).includes("/mix-coach?"))
          sizes.push(init?.body instanceof Blob ? init.body.size : -1);
        return send.call(window, input, init);
      };
    });
    const sizes = () => page.evaluate(() =>
      (window as Window & { coachPayloads?: number[] }).coachPayloads);
    await page.goto(server.url + "/studio/analyze");
    const ui = page.locator(".mixCoach");
    const article = ui.locator("article");
    const input = ui.getByLabel("Câu hỏi cho Coach");
    const data = fixture(true);
    await page.getByLabel("Chọn âm thanh").setInputFiles(data);
    const ask = async (question: string) => {
      await input.fill(question);
      await input.press("Enter");
    };
    await ask("Đẩy tín hiệu lên mà chặn đỉnh trong Fruity Limiter ở trang nào?");
    await expect(article.locator("a[href*=image-line]").first()).toBeVisible();
    await expect(article).not.toContainText("Số đo trên tệp");
    expect(await sizes()).toEqual([0]);
    await ask("Kiểm tra mono ở giây 4");
    await expect(article).toContainText("4.000–4.500 s");
    await ask("Em giữ một nốt trầm suốt mấy lần đổi hợp âm phía trên để làm gì?");
    await expect(article).toContainText("Pedal Point");
    await expect(article).not.toContainText("4.000–4.500 s");
    await article.screenshot({ path: info.outputPath("pedal.png") });
    expect(await sizes()).toEqual([0, data.buffer.length, 0]);
  });

test("PC true peak reports interpolation separately and keeps the measured range @pc",
  async ({ page, server }, info) => {
    const { fixture } = await import("./coach-flow");
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(server.url + "/studio/analyze");
    await page.getByLabel("Chọn âm thanh").setInputFiles(fixture(false));
    const ui = page.locator(".mixCoach");
    const article = ui.locator("article");
    const input = ui.getByLabel("Câu hỏi cho Coach");
    await input.fill("Đo true peak từ 1 đến 3 giây");
    await input.press("Enter");
    await expect(article.locator("h3")).toContainText("Đỉnh nội suy 4×");
    await expect(article).toContainText("1.000–3.000 s");
    await article.getByText("Vì sao? · Số đo trên tệp", { exact: true }).click();
    await expect(article.getByText(/A · Đỉnh mẫu/)).toBeVisible();
    await expect(article.getByText(/A · Đỉnh nội suy 4×/)).toBeVisible();
    await article.screenshot({ path: info.outputPath("interpolated.png") });
    await input.fill("Tại sao lại như vậy?");
    await input.press("Enter");
    await expect(article).toContainText("bộ lọc đa pha");
    await expect(article).toContainText("1.000–3.000 s");
    await input.fill("Đo đỉnh mẫu từ 1 đến 3 giây");
    await input.press("Enter");
    await expect(article.locator("h3")).toContainText("Đỉnh mẫu A");
    await expect(article).not.toContainText("Đỉnh nội suy 4× (ước tính)");
  });

test("PC flags a peak at the cut without moving the learner's selection @pc",
  async ({ page, server }, info) => {
    const { fixture } = await import("./coach-flow");
    const data = fixture(false);
    const end = data.buffer.readUInt32LE(24) * 3;
    data.buffer.writeInt16LE(30000, 44 + (end - 1) * 4);
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    await page.getByLabel("Chọn âm thanh").setInputFiles(data);
    const ui = page.locator(".mixCoach");
    const input = ui.getByLabel("Câu hỏi cho Coach");
    const article = ui.locator("article");
    await input.fill("Đo true peak từ 1 đến 3 giây");
    await input.press("Enter");
    await expect(article).toContainText("A sát cuối");
    await expect(article).toContainText("1.000–3.000 s");
    await expect(article).toContainText("mở rộng vùng đo");
    await article.screenshot({ path: info.outputPath("peak-at-cut.png") });
    await input.fill("Đo true peak từ 1 đến 4 giây");
    await input.press("Enter");
    await expect(article).toContainText("1.000–4.000 s");
    await expect(article).not.toContainText("A sát cuối");
  });
