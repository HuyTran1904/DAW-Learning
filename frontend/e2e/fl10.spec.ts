import { test } from "./server";
import { expect } from "@playwright/test";
import { fixture } from "./coach-flow";
test("FL signal diagrams and controlled trial with local input @pc", async ({
  page,
  server,
}, info) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto(server.url + "/studio/fl?topic=Sidechain");
  const ui = page.locator(".guide10");
  await expect(ui.getByLabel("So sánh")).toHaveValue("Sidechain");
  const pick = ui.getByLabel("Sơ đồ");
  for (let n = 0; n < 15; n++) {
    await pick.selectOption(String(n));
    await ui.locator(".chain10 button").last().click();
    await expect(ui.locator(".chain10 button").last()).toHaveAttribute(
      "aria-pressed",
      "true",
    );
    await expect(ui.locator(".diagram10>p")).not.toBeEmpty();
  }
  await pick.selectOption("9");
  await ui.getByText("Nghe B", { exact: true }).click();
  await page.screenshot({ path: info.outputPath("fl.png") });
  await ui.getByLabel("So sánh").selectOption("Mức giọng");
  await expect(ui.locator(".player10")).toHaveCount(0);
  const sent: string[] = [];
  page.on("request", (r) => {
    if (r.method() !== "GET") sent.push(r.url());
  });
  await ui.locator("input[type=file]").setInputFiles(fixture(false));
  await expect(ui.getByText(/Đã đọc hai giây/)).toBeVisible();
  await ui.getByText("Nghe A", { exact: true }).click();
  await ui.getByText("Dừng", { exact: true }).click();
  await ui.getByText("So giọng thu của tôi").click();
  const file = ui.locator("input[type=file]").first();
  await file.setInputFiles(fixture(false));
  await expect(ui.locator(".player10")).toBeVisible();
  await ui.getByLabel("Kỹ thuật").selectOption("Ghép lượt");
  await expect(ui.locator(".player10")).toHaveCount(0);
  await ui.locator("input[type=file]").last().setInputFiles(fixture(false));
  await expect(ui.getByText(/Chưa đo được khác biệt/)).toBeVisible();
  await ui.getByLabel("Kỹ thuật").selectOption("Nhân đôi");
  await ui.getByText("Nghe B", { exact: true }).click();
  await ui.getByText("Sơ đồ và bài nghe", { exact: true }).click();
  await expect(ui.getByText("Dừng", { exact: true })).toHaveCount(0);
  expect(sent).toEqual([]);
});
