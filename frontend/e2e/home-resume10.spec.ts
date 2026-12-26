import { test } from "./server";
import { expect } from "@playwright/test";

test("Home waits for the real notebook, then offers recovery if unavailable @pc", async ({
  page,
  server,
}, info) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto(server.url + "/learn/self/Z01.02");
  const ui = page.locator(".self");
  await ui.getByLabel("Hồ sơ làm nhạc").fill("QA");
  await ui.getByLabel("Tên dự án").fill("Lưu trên máy");
  await ui.getByRole("button", { name: "Mở sổ trên máy" }).click();
  await ui.getByText("Có hướng dẫn", { exact: true }).click();
  await ui.getByText("Bước tiếp theo", { exact: true }).click();
  await ui.getByText("Lưu nháp", { exact: true }).click();
  await expect(ui.getByRole("status")).toContainText("đã lưu");
  let unblock!: () => void;
  const pending = new Promise<void>((resolve) => {
    unblock = resolve;
  });
  await page.route(
    "**/self/read",
    async (route) => {
      await pending;
      await route.abort();
    },
    { times: 1 },
  );
  const read = page.waitForRequest("**/self/read");
  await page.goto(server.url + "/today");
  await read;
  const panel = page.locator(".study10");
  try {
    await expect(panel.getByRole("status")).toBeVisible();
    await expect(panel).not.toContainText(/Z01.01|0\/350|0 lượt ôn/);
    await expect(panel.locator("a.action10")).toHaveCount(0);
  } finally {
    unblock();
  }
  await expect(panel.getByRole("alert")).toBeVisible();
  await expect(panel).not.toContainText("Z01.01");
  await panel.getByRole("button", { name: "Thử đọc lại" }).click();
  await expect(panel.locator("a.action10")).toContainText("Tiếp tục · Z01.02");
  await expect(panel).toContainText("Bước 2");
  await page.screenshot({ path: info.outputPath("returning.png") });
});
