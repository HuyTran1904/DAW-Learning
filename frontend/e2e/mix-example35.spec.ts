import { expect } from "@playwright/test";
import { test } from "./server";

test(
  "PC Coach plays local mix examples on request and drops them on topic change",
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
    const input = coach.getByLabel("Câu hỏi cho Coach");
    const ask = async (text: string) => {
      await input.fill(text);
      await coach.getByText("Hỏi Coach", { exact: true }).click();
    };
    const button = (name: string) => article.getByRole("button", { name, exact: true });
    const slider = article.getByLabel("Vị trí trong đoạn nghe");
    const question = "Attack trong Pro-C ảnh hưởng đầu tiếng snare ra sao?";
    await ask(question);
    await expect(button("Nghe ví dụ A/B")).toBeVisible();
    await expect(slider).toHaveCount(0);
    const pending = page.waitForRequest((r) => r.url().includes("/mix-coach?"));
    await button("Nghe ví dụ A/B").click();
    const req = await pending;
    expect(new URL(req.url()).searchParams.get("size")).toBe("0");
    expect(req.postDataBuffer()?.length ?? 0).toBe(0);
    await expect(input).toHaveValue(question);
    await expect(article).toContainText("So sánh hai âm tổng hợp");
    await expect(article).toContainText("35 ms");
    await expect(article).not.toContainText("Nghe tại mốc");
    await article.getByLabel("Cân RMS khi nghe").check();
    await article.getByLabel("Lặp đoạn", { exact: true }).check();
    await button("A · Vào nén nhanh").click();
    await expect.poll(async () => Number(await slider.inputValue())).toBeGreaterThan(.2);
    await button("B · Vào nén chậm").click();
    await expect(coach).toContainText("Đang nghe B · Vào nén chậm");
    await expect(button("B · Vào nén chậm")).toHaveAttribute("aria-pressed", "true");
    await expect(article).toContainText("Hệ số nghe × 0.");
    await button("Dừng nghe").click();
    await expect(slider).toHaveValue("0");
    await article.screenshot({ path: info.outputPath("attack.png") });
    await ask("Ghi nốt MIDI trong FL Studio");
    await expect(article.locator("a[href*='image-line.com']")).toHaveCount(1);
    await expect(slider).toHaveCount(0);
    await expect(button("Nghe ví dụ A/B")).toHaveCount(0);
    expect(faults).toEqual([]);
  },
);
