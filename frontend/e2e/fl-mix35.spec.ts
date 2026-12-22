import { expect } from "@playwright/test";
import { test } from "./server";

test("PC FL ping pong shows alternating stereo peaks and keeps blind trials private", { tag: "@pc" },
  async ({ page, server }, info) => {
    test.setTimeout(60000);
    await page.setViewportSize({ width: 1366, height: 768 });
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const panel = coach.locator(".listeningComparison");
    const article = coach.locator("article");
    const input = coach.getByLabel("Câu hỏi cho Coach");
    await input.fill("Delay qua lại hai bên trong Fruity Delay 3");
    await input.press("Enter");
    await expect(article.locator("a[href*='image-line.com']")).toHaveCount(1);
    await article.getByRole("button", { name: "Nghe ví dụ A/B" }).click();
    const channels = panel.getByRole("img").locator("g path:last-child");
    await expect(channels).toHaveCount(2);
    const peaks = () => channels.evaluateAll((paths) =>
      paths.map((path) => Array.from(path.getAttribute("d")!.matchAll(/M(\d+) /g), (m) => Number(m[1]))));
    const [left, right] = await peaks();
    expect(left).toEqual(right);
    await panel.getByRole("button", { name: "B · Vọng đổi bên" }).click();
    const cursor = panel.getByRole("slider", { name: "Vị trí trong đoạn nghe" });
    await expect.poll(async () => Number(await cursor.inputValue())).toBeGreaterThan(.1);
    await expect(panel).toContainText("Trên · Trái");
    const slots = (await peaks()).map((xs) => [...new Set(xs.map((x) => Math.floor(x / 60)))]);
    expect(slots).toEqual([[0, 1, 3], [0, 2, 4]]);
    await panel.screenshot({ path: info.outputPath("fl-stereo.png") });
    await panel.getByRole("button", { name: "Thử nghe giấu đáp án" }).click();
    await expect(panel.getByRole("img")).toHaveCount(0);
    await expect(panel).not.toContainText("Trên · Trái");
    await expect(panel).not.toContainText("Vọng đổi bên");
    await panel.getByRole("button", { name: "Âm X" }).click();
    await expect.poll(async () => Number(await cursor.inputValue())).toBeGreaterThan(.1);
    await panel.screenshot({ path: info.outputPath("fl-stereo-blind.png") });
    expect(errors).toEqual([]);
  });
