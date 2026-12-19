import { test } from "./server";
import { expect } from "@playwright/test";
for (const speed of ["0.75", "1.25"])
  test(
    "turn off loop after three wraps at " + speed,
    { tag: "@pc" },
    async ({ page, server }) => {
      await page.setViewportSize({ width: 1366, height: 768 });
      await page.goto(server.url + "/practice");
      const btn = (name: string) =>
        page.getByRole("button", { name, exact: true });
      for (const [name, value] of [
        ["Đầu (s)", "0.5"],
        ["Cuối (s)", "1.5"],
      ]) {
        const field = page.getByLabel(name);
        await field.fill(value);
        await field.press("Enter");
      }
      await page.getByLabel("Tốc độ phát").selectOption(speed);
      await btn("Nghe B").click();
      const position = await page.evaluate(
        () =>
          new Promise<number>((resolve) => {
            const seek =
              document.querySelector<HTMLInputElement>('[aria-label="Tua"]')!;
            let last = 0.5,
              wraps = 0;
            function tick() {
              const t = seek.valueAsNumber;
              if (last - t > 0.5) wraps++;
              last = t;
              if (wraps >= 3 && t > 0.85 && t < 1.1) {
                document
                  .querySelector<HTMLButtonElement>('[aria-label="Lặp đoạn"]')!
                  .click();
                resolve(t);
              } else requestAnimationFrame(tick);
            }
            tick();
          }),
      );
      await expect(btn("Lặp đoạn")).toHaveAttribute("aria-pressed", "false");
      const seek = page.getByLabel("Tua", { exact: true });
      await page.waitForFunction(
        (t) =>
          Number(
            document.querySelector<HTMLInputElement>('[aria-label="Tua"]')!
              .value,
          ) >
          t + 0.06,
        position,
      );
      await expect(btn("Nghe B")).toHaveAttribute("aria-pressed", "true");
      await expect(btn("Phát mẫu")).toBeVisible();
      console.log(
        "disabled at",
        position,
        "stopped at",
        await seek.inputValue(),
      );
      await expect(seek).toHaveValue("1.5", { timeout: 750 });
      await expect(page.locator(".needle")).toHaveCSS("left", /px$/);
      expect(
        await page.locator(".needle").evaluate((el) => el.style.left),
      ).toBe("37.5%");
      await expect(page.locator(".transport output")).toHaveText("1.50 / 4 s");
      await page.screenshot({
        path:
          "../.local-grading/pc-2.1.1-2.2/" +
          process.env.PC_STAGE +
          "-end-" +
          speed +
          ".png",
      });
      await btn("Phát mẫu").click();
      await expect(btn("Nghe B")).toHaveAttribute("aria-pressed", "true");
      await btn("Tạm dừng").click();
      const paused = await seek.inputValue();
      await btn("Lặp đoạn").click();
      await expect(seek).toHaveValue(paused);
    },
  );
test(
  "new round keeps readable hover",
  { tag: "@pc" },
  async ({ page, server }) => {
    await page.goto(server.url + "/practice");
    await page.getByText("Xem lời giải", { exact: true }).click();
    const next = page.getByRole("button", { name: "Lượt mới", exact: true });
    await next.hover();
    await page.screenshot({
      path:
        "../.local-grading/pc-2.1.1-2.2/" + process.env.PC_STAGE + "-hover.png",
    });
    const ratio = await next.evaluate((el) => {
      const lum = (color: string) =>
        color
          .match(/\d+/g)!
          .slice(0, 3)
          .reduce((s, c, i) => {
            const v = Number(c) / 255;
            return (
              s +
              [0.2126, 0.7152, 0.0722][i] *
                (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)
            );
          }, 0.05);
      const s = getComputedStyle(el),
        a = lum(s.color),
        b = lum(s.backgroundColor);
      return Math.max(a / b, b / a);
    });
    console.log("hover ratio", ratio);
    expect(ratio).toBeGreaterThanOrEqual(4.5);
  },
);

test(
  "pad state follows input and audio clock",
  { tag: "@pc" },
  async ({ page, server }) => {
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/practice");
    const pad = page.locator(".pads button").first();
    const playing = page.locator(".pads button[data-playing]");
    const snap = async (name: string) =>
      page.screenshot({
        path:
          "../.local-grading/pc-2.1.1-2.2/" +
          process.env.PC_STAGE +
          "-pad-" +
          name +
          ".png",
      });
    await expect(pad).toHaveCSS("box-shadow", "none");
    await snap("idle");
    await pad.hover();
    await expect(pad).toHaveCSS("background-color", "rgb(51, 70, 93)");
    await snap("hover");
    await page.mouse.down();
    await expect(pad).toHaveCSS("background-color", "rgb(215, 198, 247)");
    await snap("held");
    await page.mouse.up();
    await page.mouse.move(0, 0);
    await page.keyboard.down("a");
    await expect(pad).toHaveAttribute("data-held", "");
    await page.keyboard.up("a");
    await expect(pad).not.toHaveAttribute("data-held", "");
    await page.getByRole("button", { name: "Phát nhịp" }).click();
    await expect(playing.first()).toHaveCSS(
      "background-color",
      "rgb(24, 74, 73)",
    );
    await snap("playing");
    await page.keyboard.press("Escape");
    await expect(playing).toHaveCount(0);
    await page.keyboard.down("s");
    await page.evaluate(() => window.dispatchEvent(new Event("blur")));
    await expect(
      page.locator(".pads [data-held], .pads [data-playing]"),
    ).toHaveCount(0);
    await page.keyboard.up("s");
  },
);
