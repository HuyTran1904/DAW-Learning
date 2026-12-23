import { capturePrefix } from "./capture-path";
import { expect } from "@playwright/test";
import { test } from "./server";
import { listen } from "./listen";
const shot = (name: string) =>
  capturePrefix("coach-3") + name + ".png";
for (const [from, to, y] of [
  ["learn", "progress", 650],
  ["studio", "learn", 630],
] as const)
  test("navigation " + from, { tag: "@pc" }, async ({ page, server }) => {
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/" + from);
    await page.locator("main h1").first().waitFor();
    await page.waitForFunction(
      (n) => document.documentElement.scrollHeight >= innerHeight + n,
      y,
    );
    await page.evaluate((n) => scrollTo(0, n), y);
    const pos = await page.evaluate(() => scrollY);
    expect(pos).toBeGreaterThan(400);
    const link = page.locator('nav a[href="/' + to + '"]');
    if (from === "learn") await link.click();
    else await link.press("Enter");
    await page.locator("main h1").first().waitFor();
    await page.screenshot({ path: shot(from) });
    await expect.poll(() => page.evaluate(() => scrollY)).toBe(0);
    await expect(page.locator("main")).toBeFocused();
    await page.goBack();
    await expect.poll(() => page.evaluate(() => scrollY)).toBe(pos);
    await page.goForward();
    await expect.poll(() => page.evaluate(() => scrollY)).toBe(0);
  });
test("path map", { tag: "@pc" }, async ({ page, server }) => {
  await page.goto(server.url + "/learn");
  await page
    .getByText("Bạn đang ở đây", { exact: true })
    .waitFor({ timeout: 5000 });
  await page.locator(".pathMap summary").first().press("Enter");
  await page.locator(".pathMap details details summary").first().press("Enter");
  await expect(page.locator(".pathMap details[open] a").first()).toBeVisible();
});
test("advance once and resume", { tag: "@pc" }, async ({ page, server }) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  const nav = (to: string) => page.locator('nav a[href="/' + to + '"]').click();
  const id = () => page.evaluate(() => sessionStorage.dailyEQ);
  await page.goto(server.url + "/practice/clap");
  await page.getByRole("button", { name: "Nghe mẫu", exact: true }).click();
  await page.getByLabel("Sang trái").click();
  await page.getByText("Đã lưu nháp").waitFor();
  await page.getByText("Kiểm tra bài", { exact: true }).click();
  await page
    .getByText(/Đạt mục tiêu/)
    .first()
    .waitFor();
  await nav("today");
  await expect(page.locator(".plan")).toContainText("1/1");
  await page.screenshot({ path: shot("plan") });
  await expect
    .soft(page.locator(".hero .cta"))
    .toHaveAttribute("href", "/practice", { timeout: 1500 });
  await nav("practice");
  await listen(page);
  await page.getByText("X giống A", { exact: true }).click();
  await page.getByText("Lượt mới", { exact: true }).waitFor();
  const first = await id();
  await page.reload();
  await page.getByText("Lượt mới", { exact: true }).waitFor();
  await nav("progress");
  await page.getByText("Nghe lượt tiếp", { exact: true }).click();
  await expect.poll(id).not.toBe(first);
  await page.getByText("Xem lời giải", { exact: true }).waitFor();
  const second = await id();
  await page.reload();
  await page.getByText("Xem lời giải", { exact: true }).waitFor();
  expect(await id()).toBe(second);
  await nav("progress");
  await page.getByText("Nghe lượt tiếp", { exact: true }).click();
  await page.getByText("Xem lời giải", { exact: true }).click();
  await page.getByText("Lượt mới", { exact: true }).waitFor();
  expect(await id()).toBe(second);
  await page
    .locator(".quests")
    .getByText(/Luyện ABX/)
    .click();
  await expect.poll(id).not.toBe(second);
  await expect(page.locator(".quests")).toContainText("1/3");
});
