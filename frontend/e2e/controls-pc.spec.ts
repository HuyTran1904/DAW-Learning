import { test } from "./server";
import { expect } from "@playwright/test";
import { listen } from "./listen";
test(
  "all pads, keyboard isolation, escape and cleanup",
  { tag: "@pc" },
  async ({ page, server }) => {
    await page.addInitScript(() => {
      const start = AudioBufferSourceNode.prototype.start;
      const contexts = new Set<BaseAudioContext>();
      Object.assign(window, { contexts });
      AudioBufferSourceNode.prototype.start = function (...args) {
        contexts.add(this.context);
        if (this.buffer!.duration < 1) {
          const tones = JSON.parse(document.body.dataset.sounds || "[]");
          tones.push(this.buffer!.getChannelData(0).slice(1, 25).join(","));
          document.body.dataset.sounds = JSON.stringify(tones);
        }
        return start.apply(this, args);
      };
    });
    await page.goto(server.url + "/practice");
    const pads = page.locator(".pads button");
    await expect(pads).toHaveCount(12);
    for (const pad of await pads.all()) await pad.click();
    await page.keyboard.type("asdfghjklzxc");
    const sounds = () =>
      page.evaluate(
        () => JSON.parse(document.body.dataset.sounds || "[]") as string[],
      );
    const s = await sounds();
    expect(s.slice(12)).toEqual(s.slice(0, 12));
    expect(new Set(s).size).toBe(12);
    await page.keyboard.down("a");
    await page.keyboard.down("a");
    await page.keyboard.up("a");
    await page.getByLabel("Tempo", { exact: true }).focus();
    await page.keyboard.press("a");
    await page.keyboard.press("Control+a");
    expect(await sounds()).toHaveLength(25);
    await page.getByRole("button", { name: "Phát nhịp" }).click();
    await page.keyboard.press("Escape");
    await expect(page.getByRole("button", { name: "Phát nhịp" })).toBeVisible();
    await page.locator('nav a[href="/today"]').click();
    await page.waitForFunction(() =>
      Array.from(
        (window as unknown as { contexts: Set<BaseAudioContext> }).contexts,
      ).every((c) => c.state === "closed"),
    );
  },
);
test(
  "correct and incorrect ABX, load retry, matching EQ position",
  { tag: "@pc" },
  async ({ page, server }) => {
    await page.route("**/daily/*/X", (r) => r.abort(), { times: 1 });
    await page.goto(server.url + "/practice");
    await page.getByRole("button", { name: "Thử lại" }).click();
    for (const correct of [true, false]) {
      await listen(page);
      const id = await page.evaluate(() => sessionStorage.dailyEQ);
      const get = async (n: string) =>
        (
          await page.request.get(server.url + "/api/v1/daily/" + id + "/" + n)
        ).body();
      const a = (await get("A")).equals(await get("X"));
      await page
        .getByText("X giống " + (a === correct ? "A" : "B"), { exact: true })
        .click();
      await expect(page.locator(".answers b")).toContainText(
        correct ? "Chính xác" : "Chưa đúng",
      );
      await page.getByLabel("Q", { exact: true }).fill("4");
      await page.getByLabel("Q", { exact: true }).press("Enter");
      await expect(page.locator(".eq circle title")).toContainText("Q 4");
      await page.getByRole("button", { name: "Nghe EQ" }).click();
      await page.waitForFunction(
        () =>
          Number(
            document.querySelector<HTMLInputElement>('[aria-label="Tua"]')
              ?.value,
          ) > 0.4,
      );
      await page.getByRole("button", { name: "Bypass" }).click();
      expect(
        Number(await page.getByLabel("Tua", { exact: true }).inputValue()),
      ).toBeGreaterThan(0.38);
      await page.keyboard.press("Escape");
      await page.getByText("Lượt mới", { exact: true }).click();
    }
    await expect(page.locator(".master p")).toHaveText("1/2 lượt đúng");
  },
);
