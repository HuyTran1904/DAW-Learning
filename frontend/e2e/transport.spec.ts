import { test } from "./server";
import { expect } from "@playwright/test";
test("20 loops of one beat", { tag: "@pc" }, async ({ server, page }) => {
  await page.goto(server.url + "/practice/triad");
  await page
    .getByRole("combobox", { name: "Đến", exact: true })
    .selectOption("1");
  await page.getByText("▶ Nghe mẫu").click();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) => {
        const line = document.querySelector<HTMLElement>(".trdPlayhead")!;
        let prev = 0,
          wraps = 0;
        function update() {
          const x = line.getBoundingClientRect().left;
          if (x < prev - 50) wraps++;
          if (wraps === 20) {
            resolve();
            return;
          }
          prev = x;
          requestAnimationFrame(update);
        }
        update();
      }),
  );
  await page.getByText("Dừng", { exact: true }).click();
  await expect(page.locator(".trdPlayhead")).toHaveCount(0);
});
test(
  "20 changes of lesson close all audio contexts",
  { tag: "@pc" },
  async ({ server, page }) => {
    await page.addInitScript(() => {
      const original = AudioContext.prototype.close;
      const create = AudioContext.prototype.createBufferSource;
      let count = 0;
      AudioContext.prototype.createBufferSource = function () {
        document.body.dataset.contexts = String(++count);
        return create.call(this);
      };
      AudioContext.prototype.close = async function () {
        await original.call(this);
        document.body.dataset.contexts = String(--count);
      };
    });
    await page.goto(server.url + "/practice");
    for (let i = 0; i < 20; i++) {
      await page.getByRole("button", {name:"Bài tập khác"}).click();
      await page
        .getByRole("menuitem", {name:i % 2 ? /Dựng hợp âm Đô trưởng/ : /Rút ngắn nốt bass/})
        .click();
      await page.getByText("▶ Nghe mẫu").click();
      await expect(page.locator("body")).toHaveAttribute("data-contexts", "1");
      await page.locator(".trdBackPill").getByText("Luyện tập").click();
      await expect(page.locator("body")).toHaveAttribute("data-contexts", "0");
    }
  },
);
