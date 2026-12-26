import { test } from "./server";
import { expect } from "@playwright/test";
test("Progressive practice keeps work and size @pc", async ({
  page,
  server,
}, info) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto(server.url + "/learn/self/Z01.01");
  const ui = page.locator(".self");
  const click = (name: string) =>
    ui.getByRole("button", { name, exact: true }).click();
  await ui.getByLabel("Hồ sơ làm nhạc").fill("qa");
  await ui.getByLabel("Tên dự án").fill("Học từng phần");
  await click("Mở sổ trên máy");
  await expect(ui.locator("#review91")).toBeHidden();
  await click("Học từ đầu");
  await expect(ui.getByText("Hiểu nguyên lý · đọc tự do")).toBeVisible();
  await expect(ui.locator("#stages10")).toBeFocused();
  await page.keyboard.press("ArrowRight");
  await expect(ui.locator(".teaching .step91")).toBeVisible();
  await click("Bước tiếp theo");
  await page.screenshot({ path: info.outputPath("stage.png") });
  await click("Nộp bài");
  const product = ui.getByLabel(/Sản phẩm · tên/);
  await product.fill("Dự án đầu");
  await click("Đánh giá");
  await expect(ui.locator("#review91")).toBeVisible();
  await expect(product).toBeHidden();
  await click("Phần trước");
  await expect(product).toHaveValue("Dự án đầu");
  await ui.getByLabel("Bố cục").selectOption("Cạnh FL Studio");
  await ui.locator(".stageTools select").last().selectOption("22");
  await page.setViewportSize({ width: 800, height: 900 });
  await expect(page.locator(".sidebar")).toBeHidden();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  await click("Lưu nháp");
  await expect(ui.getByRole("status")).toContainText("đã lưu");
  await click("Ôn tập");
  await expect(ui.getByText(/Hoàn tất tự kiểm/)).toBeVisible();
});
