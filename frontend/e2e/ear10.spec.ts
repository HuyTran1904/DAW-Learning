import { expect, type Page } from "@playwright/test";
import { join } from "node:path";
import { test } from "./server";
import { wave24 } from "../src/pcm10";

async function listen(page: Page, url: string, id: string) {
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto(url + "/learn/self/" + id);
  const ui = page.locator(".self");
  await ui.getByLabel("Hồ sơ làm nhạc").fill("QA");
  await ui.getByLabel("Tên dự án").fill("Đối chiếu");
  await ui.getByRole("button", { name: "Mở sổ trên máy" }).click();
  await ui
    .locator("#stages10")
    .getByText("Nghe thử", { exact: true })
    .press("Enter");
  return ui.locator(".listen10");
}

function wav(gain: number) {
  const pcm = new Float32Array(48000);
  for (let i = 0; i < 24000; i++)
    pcm[i] = Math.sin((2 * Math.PI * 440 * i) / 48000) * gain;
  return {
    name: "scope.wav",
    mimeType: "audio/wav",
    buffer: Buffer.from(wave24([pcm], 48000)),
  };
}

test("Local windows handle malformed files, ABX, mono reset and privacy @pc", async ({
  page,
  server,
}, info) => {
  const panel = await listen(page, server.url, "Z01.08");
  const uploads: string[] = [];
  page.on("request", (r) => {
    if (r.method() !== "GET" || !r.url().startsWith(server.url + "/"))
      uploads.push(r.url());
  });
  const file = panel.getByLabel("WAV A", { exact: true }),
    open = panel.getByText("Mở hai đoạn", { exact: true });
  await file.setInputFiles({ ...wav(0.5), buffer: Buffer.from("bad") });
  await expect(panel.getByRole("alert")).toBeVisible();
  await expect(open).toBeDisabled();
  await file.setInputFiles(wav(0.5));
  await expect(open).toBeEnabled();
  await expect(panel.getByLabel("B nghe từ")).toHaveValue("0.5");
  await panel.getByLabel("B nghe từ").fill("0");
  await open.click();
  const player = panel.locator(".player10");
  await expect(player).toContainText("Không phát hiện");
  await expect(player.getByLabel("Cân RMS")).toBeDisabled();
  await panel.getByLabel("Độ dài (s)").fill("0.4");
  await expect(player).toHaveCount(0);
  await panel.getByLabel("B nghe từ").fill("1");
  await open.click();
  await expect(panel.getByRole("alert")).toContainText("Mốc nghe");
  await panel.getByLabel("Độ dài (s)").fill("0.5");
  await panel.getByText("Cuối tệp A → B").click();
  await open.click();
  await expect(panel).toContainText("im hoàn toàn");
  await expect(player).toContainText("X trùng với");
  await panel.getByText("Đo hai đoạn gốc").click();
  await expect(panel).toContainText("-6.0 dBFS");
  await expect(panel).toContainText("−∞ dBFS");
  await panel.screenshot({ path: info.outputPath("wave-desk.png") });
  const guess = player.getByText("X giống A", { exact: true });
  for (const c of "ABX") {
    await player.getByText("Nghe " + c, { exact: true }).click();
    await page.waitForTimeout(300);
  }
  await expect(guess).toBeEnabled();
  await player.getByRole("button", { name: "Chưa chắc", exact: true }).click();
  await expect(player.locator(".rounds10")).toContainText(
    "0 đúng · 0 sai · 1 chưa chắc",
  );
  await player.getByText("Lượt khác", { exact: true }).click();
  await expect(player.locator(".rounds10")).toContainText("1 chưa chắc");
  await expect(guess).toBeDisabled();
  for (const ch of "ABX") {
    await player.getByText("Nghe " + ch, { exact: true }).click();
    await page.waitForTimeout(300);
  }
  await expect(guess).toBeEnabled();
  await player.getByLabel("Mono").check();
  await expect(player.locator(".rounds10")).toHaveCount(0);
  await expect(guess).toBeDisabled();
  await expect(player.getByText("Phát", { exact: true })).toBeVisible();
  expect(uploads).toEqual([]);
});

test("Swapping C retains the correct sources and cancels identical normalized trials @pc", async ({
  page,
  server,
}) => {
  const panel = await listen(page, server.url, "A02.10");
  const mode = panel.getByRole("combobox", { name: /Đối chiếu/ });
  const open = panel.getByText("Mở hai đoạn", { exact: true });
  for (const k of ["A", "B", "C"]) {
    if (k === "C") await mode.selectOption("AC");
    await panel
      .getByLabel("WAV " + k, { exact: true })
      .setInputFiles(wav(k === "A" ? 0.5 : 0.25));
    await expect(
      panel.locator(".files10 small:visible").filter({ hasText: "1.000 s" }),
    ).toHaveCount(k === "A" ? 1 : 2);
  }
  await open.click();
  const player = panel.locator(".player10");
  await expect(player).toContainText("Không phát hiện");
  await player.getByLabel("Cân RMS").uncheck();
  await expect(player).toContainText("X trùng với");
  await mode.selectOption("BC");
  await expect(player).toHaveCount(0);
  await open.click();
  await player.getByLabel("Cân RMS").uncheck();
  await expect(player).toContainText("Không phát hiện");
});

const signal = process.env.DAW_FACTORY_RENDER,
  silent = process.env.DAW_FACTORY_SILENT;
if (signal && silent)
  test("Compare local FL Studio exports at native sample rates @pc", async ({
    page,
    server,
  }) => {
    const panel = await listen(page, server.url, "I07.03");
    await panel
      .getByLabel("WAV A", { exact: true })
      .setInputFiles(join(signal, "flkeys.wav"));
    await panel
      .getByLabel("WAV B", { exact: true })
      .setInputFiles(join(silent, "flkeys.wav"));
    await panel.getByText("Mở hai đoạn", { exact: true }).click();
    await expect(panel).toContainText("im hoàn toàn");
    await expect(panel).toContainText("X trùng với");
    await panel.getByText("Nghe A", { exact: true }).click();
    await expect(panel.getByText("Tạm dừng", { exact: true })).toBeVisible();
    await panel.getByText("Dừng", { exact: true }).click();
  });

test("F03.02 plays a chord inversion, exports the comparison and drops playback on source switch @pc", async ({
  page,
  server,
}, info) => {
  const panel = await listen(page, server.url, "F03.02");
  const player = panel.locator(".player10");
  await expect(player.locator("output")).toContainText("4,00 s");
  await expect(player.getByText("X giống B", { exact: true })).toBeDisabled();
  for (const k of "ABX") {
    await player.getByText("Nghe " + k, { exact: true }).click();
    await page.waitForTimeout(260);
  }
  await player.getByText("X giống B", { exact: true }).click();
  await expect(player).toContainText("Mi thành đáy");
  await player.getByText("Dừng", { exact: true }).click();
  await panel
    .getByText("Xem cách làm trên Piano roll", { exact: false })
    .press("Enter");
  await expect(panel.locator(".example10 details svg rect")).toHaveCount(12);
  await expect(page.locator(".self .savebar")).toHaveCSS("position", "static");
  await panel.screenshot({ path: info.outputPath("inversion.png") });
  for (const [action, name] of [
    ["Tải MIDI B", "F03.02-B.mid"],
    ["Tải WAV A", "F03.02-A.wav"],
  ]) {
    const done = page.waitForEvent("download");
    await panel.getByText(action, { exact: true }).click();
    const file = await done;
    expect(file.suggestedFilename()).toBe(name);
    expect(await file.failure()).toBeNull();
  }
  await player.getByText("Nghe A", { exact: true }).click();
  await panel.getByText("Dùng WAV của tôi", { exact: true }).click();
  await expect(player).toHaveCount(0);
  await panel.getByText("Ví dụ trong bài", { exact: true }).click();
  await expect(player.getByText("X giống B", { exact: true })).toBeDisabled();
  await expect(player.getByText("Phát", { exact: true })).toBeVisible();
});
test("5/8 example keeps two groups of five at desktop split width @pc", async ({
  page,
  server,
}, info) => {
  const panel = await listen(page, server.url, "A03.06");
  await page.setViewportSize({ width: 960, height: 1080 });
  await page
    .getByRole("combobox", { name: /Bố cục/ })
    .selectOption({ label: "Cạnh FL Studio" });
  await expect(panel.locator(".player10 output")).toContainText("2,50 s");
  await panel
    .getByText("Xem cách làm trên Piano roll", { exact: false })
    .click();
  await expect(panel.locator(".example10 details svg>g>g")).toHaveCount(20);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  await panel.screenshot({ path: info.outputPath("meter58.png") });
});

test("Long stereo excerpt, phase cancellation and repeated audio release @pc", async ({
  page,
  server,
}) => {
  test.setTimeout(90000);
  await page.addInitScript(() => {
    const resume = AudioContext.prototype.resume;
    const seen = new Set<AudioContext>();
    AudioContext.prototype.resume = function () {
      if (!seen.has(this)) {
        seen.add(this);
        const report = () => {
          document.body.dataset.activeAudio = String(
            [...seen].filter((c) => c.state === "running").length,
          );
        };
        this.addEventListener("statechange", report);
      }
      return resume.call(this);
    };
  });
  const panel = await listen(page, server.url, "Z01.08");
  const rate = 48000;
  const left = Float32Array.from(
    { length: 24 * rate },
    (_, i) =>
      0.1 * Math.sin((2 * Math.PI * (i < 12 * rate ? 440 : 660) * i) / rate),
  );
  const right = left.map((x) => -x);
  await panel
    .getByLabel("WAV A", { exact: true })
    .setInputFiles({
      name: "phase.wav",
      mimeType: "audio/wav",
      buffer: Buffer.from(wave24([left, right], rate)),
    });
  await expect(panel.getByLabel("B nghe từ")).toHaveValue("20");
  await panel.getByLabel("Độ dài (s)").fill("12");
  await panel.getByText("Cuối tệp A → B").click();
  await expect(panel.getByLabel("B nghe từ")).toHaveValue("12");
  const open = panel.getByText("Mở hai đoạn", { exact: true });
  const player = panel.locator(".player10");
  const body = page.locator("body");
  await open.click();
  await expect(player.locator("output")).toContainText("12,00 s");
  await expect(player).toContainText("X trùng với");
  await player.getByLabel("Mono").check();
  await expect(player).toContainText("Không phát hiện");
  await expect(player.getByText("X giống B")).toBeDisabled();
  await player.getByLabel("Mono").uncheck();
  await player.getByText("Nghe A", { exact: true }).click();
  await expect(body).toHaveAttribute("data-active-audio", "1");
  await panel.getByLabel("Độ dài (s)").fill("1");
  await expect(body).toHaveAttribute("data-active-audio", "0");
  for (let i = 0; i < 8; i++) {
    await panel.getByLabel("A nghe từ").fill(String(i));
    await open.click();
    await player.getByText("Nghe B", { exact: true }).click();
    await expect(body).toHaveAttribute("data-active-audio", "1");
    await panel.getByLabel("A nghe từ").fill(String(i + 1));
    await expect(player).toHaveCount(0);
    await expect(body).toHaveAttribute("data-active-audio", "0");
  }
});
