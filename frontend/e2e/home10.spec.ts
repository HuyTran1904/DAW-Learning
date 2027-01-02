import { test } from "./server";
import { expect } from "@playwright/test";
test("First session personal choices and skip @pc", async ({
  page,
  server,
}, info) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto(server.url + "/today");
  const ui = page.locator(".study10");
  await expect(ui.locator("a.action10")).toHaveAttribute(
    "href",
    "/learn/self/Z01.01",
  );
  await ui.getByRole("button", { name: "Chọn lộ trình" }).click();
  await expect(ui.locator(".todayGoalPopover select")).toHaveCount(6);
  await expect(ui.locator(".sessionFocus select")).toHaveCount(2);
  await expect(ui.getByLabel("Thời gian buổi học")).toHaveValue("10");
  await ui.getByLabel("Mục tiêu hiện tại?").selectOption("Làm beat");
  await ui.getByLabel("Bạn muốn học thể loại nào?").selectOption("Trap");
  await ui.getByText("Áp dụng trên máy").click();
  await page.reload();
  await expect(ui.locator("a.action10")).toHaveAttribute(
    "href",
    "/learn/self/Z01.01?style=Trap",
  );
  await expect(ui.getByText(/Dùng chuột vẽ nốt/)).toBeVisible();
  await page.screenshot({ path: info.outputPath("home.png") });
  await ui.getByText("Đổi mục tiêu").click();
  await ui
    .getByLabel("Bạn đã từng sử dụng DAW chưa?")
    .selectOption("Đã làm beat");
  await ui.getByText("Áp dụng trên máy").click();
  await expect(ui.locator("a.action10")).toHaveAttribute(
    "href",
    "/learn/self/P02.06?style=Trap",
  );
  await ui.getByText("Đổi mục tiêu").click();
  await ui.getByText("Bỏ qua").click();
  await ui.locator("a.action10").click();
  await expect(page).toHaveURL(/learn\/self\/Z01.01$/);
});
