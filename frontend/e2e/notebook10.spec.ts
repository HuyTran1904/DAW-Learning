import { test } from "./server";
import { expect } from "@playwright/test";
test("Offline Coach uses actual notebook and discloses missing audio @pc", async ({
  page,
  server,
}, info) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto(server.url + "/learn/self/Z01.01");
  const ui = page.locator(".self");
  await ui.getByLabel("Hồ sơ làm nhạc").fill("qa");
  await ui.getByLabel("Tên dự án").fill("Coach");
  await ui.getByText("Mở sổ trên máy").click();
  await ui.getByText("Có hướng dẫn", { exact: true }).click();
  await ui.getByText("Bước tiếp theo").click();
  await ui.getByText("Lưu nháp", { exact: true }).click();
  await expect(ui.getByRole("status")).toContainText("đã lưu");
  await page.goto(server.url + "/studio/analyze");
  await page.getByText("Coach ngoại tuyến · đối chiếu sổ Z01.01").click();
  await expect(
    page.getByText("Chưa có số đo WAV trong lượt này."),
  ).toBeVisible();
  await page.getByLabel("BPM bạn ghi").fill("120");
  await expect(page.getByText(/một nốt đen dài khoảng 500 ms/)).toBeVisible();
  await page.getByLabel("Độ sâu", { exact: false }).first().selectOption("2");
  await page
    .getByText("Chưa có số đo WAV trong lượt này.")
    .scrollIntoViewIfNeeded();
  await page.screenshot({ path: info.outputPath("coach.png") });
  await page.getByText("Mở lại bước trong sổ").click();
  await expect(ui.locator(".teaching .step91")).toContainText(/2\s*\//);
});
