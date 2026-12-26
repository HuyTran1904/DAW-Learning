import { test } from "./server";
import { expect } from "@playwright/test";

test("PC audio startup and repeat metrics @pc", async ({
  page,
  server,
}, info) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  const cdp = await page.context().newCDPSession(page);
  await cdp.send("Performance.enable");
  async function metrics() {
    const { metrics } = await cdp.send("Performance.getMetrics");
    return Object.fromEntries(metrics.map((m) => [m.name, m.value]));
  }
  await page.addInitScript(() => {
    if (location.pathname === "/practice") {
      // Measure in the page so Playwright's polling interval isn't counted as rendering.
      const frame = () => {
        const pad = document.querySelector(".pads button");
        if (
          pad?.getClientRects().length &&
          getComputedStyle(pad).visibility === "visible"
        ) {
          performance.mark("pad-frame");
        } else requestAnimationFrame(frame);
      };
      requestAnimationFrame(frame);
    }
    let t = 0;
    const samples: number[] = [];
    Object.assign(window, { samples });
    document.addEventListener(
      "click",
      (event) => {
        if ((event.target as Element).closest(".pads button"))
          t = performance.now();
      },
      true,
    );
    const play = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function (...args) {
      play.apply(this, args);
      if (t) {
        samples.push(performance.now() - t);
        t = 0;
      }
    };
  });
  const before = await metrics();
  const start = Date.now();
  await page.goto(server.url + "/today");
  await page.locator(".continueSelf").waitFor();
  const todayMs = Date.now() - start;
  const nav = Date.now();
  await page.goto(server.url + "/practice");
  const pad = page.locator(".pads button").first();
  await expect(pad).toBeVisible();
  const practiceMs = Date.now() - nav;
  await page.waitForFunction(
    () => performance.getEntriesByName("pad-frame").length > 0,
  );
  const padFrameMs = await page.evaluate(
    () => performance.getEntriesByName("pad-frame")[0].startTime,
  );
  await page.screenshot({ path: info.outputPath("practice.png") });
  for (let k = 0; k < 6; k++) await pad.click();
  const times = await page.evaluate(
    () => (window as unknown as { samples: number[] }).samples,
  );
  expect(times).toHaveLength(6);
  const end = await metrics();
  console.log(
    "PC_METRICS",
    JSON.stringify({
      todayMs,
      practiceMs,
      padFrameMs,
      dispatchMs: times,
      scriptMs: 1000 * (end.ScriptDuration - before.ScriptDuration),
      heapBytes: end.JSHeapUsedSize,
    }),
  );
});
