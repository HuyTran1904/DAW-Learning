import { expect, type Page, type Locator } from "@playwright/test";
import { join } from "node:path";
import { test } from "./server";
import { contrasts, renderContrast } from "../src/contrasts10";
import { lessonDemos } from "../src/lessonDemo10";
import type { UnitCard } from "../src/models";
import { readFileSync } from "node:fs";

// Opt in only for the two known private FL exports. No recorded audio leaves the browser.
const signal = process.env.DAW_FACTORY_RENDER,
  silent = process.env.DAW_FACTORY_SILENT;
async function observe(page: Page) {
  await page.addInitScript(() => {
    const start = AudioBufferSourceNode.prototype.start;
    const list: { when: number; frames: number; rate: number; peak: number }[] =
      [];
    AudioBufferSourceNode.prototype.start = function (...args) {
      const result = start.apply(this, args);
      if (this.buffer) {
        const pcm = this.buffer.getChannelData(0);
        let peak = 0;
        for (const x of pcm) peak = Math.max(peak, Math.abs(x));
        list.push({
          when: args[0] ?? 0,
          frames: pcm.length,
          rate: this.buffer.sampleRate,
          peak,
        });
        document.body.dataset.buffers = JSON.stringify(list);
      }
      return result;
    };
  });
}
async function checkPair(
  page: Page,
  panel: Locator,
  index: number,
  id: string,
) {
  for (const k of "ABX") {
    const key = panel.getByText("Nghe " + k, { exact: true });
    await key.press("Enter");
    await expect(key, id).toHaveAttribute("aria-pressed", "true");
  }
  const raw = await page.locator("body").getAttribute("data-buffers");
  expect(raw, id).not.toBeNull();
  const values = JSON.parse(raw!);
  expect(values, id).toHaveLength(index + 2);
  const [a, b] = values.slice(index);
  expect(a.when, id).toBe(b.when);
  expect(a.frames, id).toBe(b.frames);
  expect(a.rate, id).toBe(b.rate);
  expect(a.peak, id).toBeGreaterThan(0.001);
  if (index === 0 && contrasts[id]) {
    const ref = renderContrast(contrasts[id]);
    for (const [i, item] of [a, b].entries()) {
      const pcm = ref[i].channels[0];
      expect(item.rate, id).toBe(48000);
      expect(item.frames, id).toBe(pcm.length);
      expect(item.peak, id).toBeCloseTo(
        pcm.reduce((peak, x) => Math.max(peak, Math.abs(x)), 0),
        5,
      );
    }
  } else expect(b.peak, id).toBe(0);
  await panel.getByText("Dừng", { exact: true }).press("Enter");
}

if (signal && silent && process.env.DAW_CHECK_LESSON_PCM === "1") {
  const byId = new Map(
    readFileSync(join(process.cwd(), "../docs/v10/LESSON_AUDIT.tsv"), "utf8")
      .trim()
      .split(/\r?\n/)
      .slice(1)
      .map((row) => {
        const [key, , , , media] = row.split("\t");
        return [key, media] as const;
      }),
  );
  const ids = [...byId.keys()].filter(
    (id) => byId.get(id) !== "none" && !lessonDemos[id],
  );
  for (let group = 0; group < 4; group++) {
    test(
      "Local browser playback through lesson sources " + (group + 1) + " @pc",
      async ({ page, server }) => {
        test.setTimeout(300000);
        expect(ids.length).toBe(212);
        const index: UnitCard[] = await (
          await page.request.get(server.url + "/api/v1/self/index")
        ).json();
        expect(index.map((c) => c.id).sort()).toEqual([...byId.keys()].sort());
        await observe(page);
        const sent: string[] = [];
        page.on("request", (r) => {
          if (
            !r.url().startsWith(server.url + "/") ||
            (r.postDataBuffer()?.length &&
              (r.postDataBuffer()?.length ?? 0) > 16384) ||
            /multipart|audio\//.test(r.headers()["content-type"] ?? "")
          )
            sent.push(r.url());
        });
        await page.setViewportSize({ width: 960, height: 1080 });
        const ui = page.locator(".self"),
          panel = ui.locator(".listen10");
        let authored = 0,
          local = 0;
        for (const id of ids.filter((_, i) => i % 4 === group)) {
          await page.goto(server.url + "/learn/self/" + id);
          await ui.getByLabel("Hồ sơ làm nhạc").fill("QA");
          await ui.getByLabel("Tên dự án").fill("Kiểm máy nghe");
          await ui.getByRole("button", { name: "Mở sổ trên máy" }).click();
          await ui
            .locator("#stages10")
            .getByText("Nghe thử", { exact: true })
            .press("Enter");
          if (contrasts[id]) {
            await checkPair(page, panel, 0, id);
            authored++;
            await panel
              .getByText("Dùng WAV của tôi", { exact: true })
              .press("Enter");
          }
          await panel.locator(".desk10 fieldset select").selectOption("AB");
          await panel
            .getByLabel("WAV A", { exact: true })
            .setInputFiles(join(signal, "flkeys.wav"));
          await expect(panel.locator(".files10 small:visible"), id).toHaveCount(
            1,
          );
          await panel
            .getByLabel("WAV B", { exact: true })
            .setInputFiles(join(silent, "flkeys.wav"));
          const open = panel.getByText("Mở hai đoạn", { exact: true });
          await expect(open, id).toBeEnabled();
          await open.press("Enter");
          await expect(panel, id).toContainText("im hoàn toàn");
          await checkPair(page, panel, contrasts[id] ? 2 : 0, id);
          local++;
          expect(sent, id).toEqual([]);
        }
        console.log("Lesson PCM", group, { authored, local });
      },
    );
  }
}
