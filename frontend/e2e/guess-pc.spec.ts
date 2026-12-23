import { capturePrefix } from "./capture-path";
import { test } from "./server";
import { expect } from "@playwright/test";
test("no silent guesses", { tag: "@pc" }, async ({ page, server }) => {
  await page.goto(server.url + "/practice");
  const answer = page.getByText("X giống A", { exact: true });
  const ids = new Set();
  for (let i = 0; i < 3; i++) {
    await answer.waitFor();
    ids.add(await page.evaluate(() => sessionStorage.dailyEQ));
    await answer.evaluate((el) => (el as HTMLButtonElement).click());
    if (await answer.isEnabled())
      await page.getByText("Lượt mới", { exact: true }).waitFor();
    if (i < 2) {
      const next = page.getByText("Lượt mới", { exact: true });
      if (await next.isVisible()) await next.click();
      else {
        await page.evaluate(() => sessionStorage.removeItem("dailyEQ"));
        await page.reload();
      }
    }
  }
  expect(ids.size).toBe(3);
  console.log(
    await page.locator(".master p").innerText(),
    await page.locator(".quests").innerText(),
  );
  await page.screenshot({
    path:
      capturePrefix("pc-2.1.1-2.2") + "-silent.png",
  });
  await expect(page.locator(".quests")).toContainText("0/3", { timeout: 1000 });
  await expect(page.locator(".master p")).toHaveText("Chưa có lượt chấm");
});
