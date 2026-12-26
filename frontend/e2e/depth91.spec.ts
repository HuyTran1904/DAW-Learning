import { test } from "./server";
import { fixture } from "./coach-flow";
import { expect } from "@playwright/test";
import type { DeepLesson } from "../src/models";
import { mkdirSync, writeFileSync, readdirSync } from "node:fs";
import { resolve } from "node:path";

const files91 = readdirSync(
  resolve(process.env.DAW_TEST_ROOT || "..", "coach/depth91"),
)
  .filter((f) => f.endsWith(".json"))
  .sort();
if (files91.length !== 350) throw Error("Expected 350 offline lessons");
for (const filename of files91) {
  const id = filename.split(".json")[0];
  test(
    "Depth " + id + " · offline lesson and draft @pc",
    async ({ page, server }, info) => {
      const denied: string[] = [];
      await page.route("**/*", (route) => {
        const url = new URL(route.request().url());
        if (
          url.origin !== server.url ||
          /ollama|generate|embedding|mix-coach|11434/.test(url.href)
        ) {
          denied.push(url.href);
          return route.abort();
        }
        return route.continue();
      });
      await page.setViewportSize({ width: 1366, height: 768 });
      const d: DeepLesson = await (
        await page.request.get(server.url + "/api/v1/self/lesson/" + id)
      ).json();
      const ui = page.locator(".self");
      const click = (name: string) =>
        ui.getByRole("button", { name, exact: true }).click();
      await page.goto(server.url + "/learn/self");
      await ui.getByLabel("Tìm theo mục tiêu").fill(id);
      await ui
        .getByRole("link", { name: new RegExp("^" + id + " ·") })
        .press("Enter");
      await expect(
        ui.getByText(d.assignment, { exact: false }).first(),
      ).toBeVisible();
      await ui.getByLabel("Hồ sơ làm nhạc").fill("qa");
      await ui.getByLabel("Tên dự án").fill("kiểm tra giao diện");
      await click("Mở sổ trên máy");
      await expect(ui.locator("#stages10")).toBeVisible();
      await expect(ui.locator("#review91")).toBeHidden();
      await expect(
        ui.locator("#stages10").getByText("Nghe thử", { exact: true }),
      ).toHaveCount(d.media === "none" ? 0 : 1);
      await click("Sổ đầy đủ");
      await click("Học từ đầu");
      const teaching = ui.locator(".teaching");
      const preparation = teaching.getByText("Chuẩn bị và kỹ năng nền");
      await preparation.press("Enter");
      await expect(
        teaching.getByText(d.alternative, { exact: true }),
      ).toBeVisible();
      for (const prerequisite of d.prerequisites) {
        await expect(
          teaching.getByRole("link", { name: prerequisite.id, exact: true }),
        ).toHaveAttribute("href", "/learn/self/" + prerequisite.id);
      }
      await preparation.press("Enter");
      await expect(teaching.getByText(/Đã dùng 0/)).toBeVisible();
      await expect(
        ui.getByText(d.principles[0], { exact: true }),
      ).toBeVisible();
      await expect(
        ui.getByText(d.steps[0].action, { exact: true }),
      ).toBeVisible();
      await click("Có hướng dẫn");
      await expect(
        teaching.getByText(d.steps[0].check, { exact: false }),
      ).toBeVisible();
      await click("Bước tiếp theo");
      await expect(
        ui.getByText(d.steps[1].action, { exact: true }),
      ).toBeVisible();
      await ui.getByText("Tự tìm lỗi · chọn dấu hiệu").click();
      await click(d.problems[1].sign);
      await expect(
        ui.getByText(d.problems[1].remedy, { exact: true }),
      ).toBeVisible();
      await expect(ui.locator(".notes91")).toContainText(d.limit);
      await ui.locator(".rubric91 > summary").click();
      await expect(ui.locator(".rubric91 select")).toHaveCount(
        d.criteria.length,
      );
      if (id === "I02.06") {
        expect(d.measure).toBe("keys");
        const panel = ui.locator(".key-measurements");
        await panel.locator("summary").press("Enter");
        const midi = panel.getByLabel("MIDI đoạn đàn");
        // Same isolated key and pedal boundary as test_key_measure91. No playback.
        const file = {
          name: "qa.mid",
          mimeType: "audio/midi",
          buffer: Buffer.from(
            "4d546864000000060001000201e04d54726b0000000c8360ff51030f424000ff2f004d54726b0000002100ff030378797a00b0404000904550836090450000b140008360b0403f00ff2f00",
            "hex",
          ),
        };
        await midi.setInputFiles(file);
        await expect(panel).toContainText("Giữ lệnh 500 ms");
        await expect(panel).toContainText("Ngân thêm theo CC64 1000 ms");
        await expect(midi).toHaveValue(/qa[.]mid$/);
        await panel
          .getByRole("button", { name: "Ghi nốt vào nháp" })
          .scrollIntoViewIfNeeded();
        await page.screenshot({ path: info.outputPath("I02.06-keys.png") });
        await click("Ghi nốt vào nháp");
        await midi.setInputFiles({ ...file, buffer: Buffer.from("invalid") });
        await expect(panel).toContainText("Chưa đọc được");
        await expect(
          panel.getByRole("button", { name: "Ghi nốt vào nháp" }),
        ).toHaveCount(0);
        await expect(panel).toContainText("PPQ 480");
      }
      if (["I07.03", "R03.05"].includes(id)) {
        expect(d.measure).toBe("abx");
        const panel = ui.locator(".blind91");
        await panel.locator("summary").press("Enter");
        const [tab] = await Promise.all([
          page.waitForEvent("popup"),
          panel.getByRole("link").click(),
        ]);
        await tab.getByLabel("Tệp A").setInputFiles(fixture(false));
        await tab.getByLabel("Tệp B").setInputFiles(fixture(true));
        await tab.getByLabel("Mốc A").fill("3");
        await tab.getByLabel("Mốc B").fill("3");
        await tab.getByText("Chuẩn bị nghe").click();
        for (let i = 0; i < 8; i++) {
          for (const letter of ["A", "B", "X"])
            await tab
              .getByRole("button", { name: "Nghe " + letter, exact: true })
              .click();
          await tab.getByText("X là A").click();
        }
        await expect(tab.getByText("Đã lưu phiên nghe")).toBeVisible();
        const event = tab.waitForEvent("download");
        await tab.getByText("Xuất CSV").click();
        const path = await (await event).path();
        const file = panel.getByLabel("CSV phiên ABX của bạn");
        await file.setInputFiles(path);
        await expect(panel).toContainText("Chọn AAAAAAAA");
        await tab.close();
        await click("Ghi phiên vào nháp");
        await file.setInputFiles({
          name: "bad.csv",
          mimeType: "text/csv",
          buffer: Buffer.from("bad"),
        });
        await expect(panel).toContainText("CSV không khớp");
        await expect(panel).toContainText("Chọn AAAAAAAA");
        await expect(
          panel.getByRole("button", { name: "Ghi phiên vào nháp" }),
        ).toHaveCount(0);
        await panel.evaluate((el) => el.scrollIntoView({ block: "center" }));
        await page.screenshot({ path: info.outputPath(id + "-blind.png") });
      }
      if (["R04.09", "R04.10", "R05.09"].includes(id)) {
        expect(d.measure).toBe("manifest");
        const panel = ui.locator(".manifest91");
        await panel.locator("summary").press("Enter");
        const values = panel.getByLabel(/Đường dẫn dự kiến/);
        await values.fill("mix/unique-private-qa.wav\ncredits.txt");
        const input = panel.getByLabel("Chọn thư mục bản sao");
        const leaks: string[] = [];
        page.on("request", (r) => {
          if (
            r.url().includes("unique-private-qa") ||
            r.postData()?.includes("unique-private-qa")
          )
            leaks.push(r.url());
        });
        for (const folder of ["original", "relocated"]) {
          const directory = info.outputPath(folder);
          mkdirSync(resolve(directory, "mix"), { recursive: true });
          writeFileSync(
            resolve(directory, "mix", "unique-private-qa.wav"),
            fixture(false).buffer,
          );
          writeFileSync(
            resolve(
              directory,
              folder === "original" ? "draft.txt" : "credits.txt",
            ),
            "QA",
          );
          await input.setInputFiles(directory);
          if (folder === "original") {
            await expect(panel).toContainText("Thiếu · credits.txt");
            await expect(panel).toContainText("Ngoài bảng kê · draft.txt");
          } else {
            await expect(panel).toContainText("Tên khớp.");
            await expect(panel).not.toContainText("draft.txt");
          }
          await click("Ghi kết quả đối chiếu");
        }
        await panel.evaluate((el) => el.scrollIntoView({ block: "center" }));
        await page.screenshot({ path: info.outputPath(id + "-manifest.png") });
        await click("Lưu nháp");
        await expect(ui.getByRole("status")).toContainText("đã lưu");
        expect(leaks).toEqual([]);
        await page.reload();
        await click("Mở sổ trên máy");
        await click("Sổ đầy đủ");
        // The lesson renders once without the book and remounts when history arrives.
        await expect(panel).toContainText("2 cảnh báo");
        await expect(panel).toContainText("0 cảnh báo");
        await panel.locator("summary").press("Enter");
        await expect(values).toBeVisible();
        await expect(values).toHaveValue("");
        await expect(
          panel.getByRole("button", { name: "Bỏ kết quả 1" }),
        ).toBeVisible();
        await expect(panel).not.toContainText("unique-private-qa");
        await click("Bỏ kết quả 1");
        await expect(panel).not.toContainText("2 cảnh báo");
      }
      await ui.locator(".notes91 textarea").first().fill("QA · thử tiếp tục");
      await click("Lưu nháp");
      await expect(ui.getByRole("status")).toContainText("đã lưu");
      await page.reload();
      await click("Mở sổ trên máy");
      await click("Sổ đầy đủ");
      if (["I07.03", "R03.05"].includes(id)) {
        const panel = ui.locator(".blind91");
        await expect(panel).toContainText("Chọn AAAAAAAA");
        await panel.locator("summary").press("Enter");
        await expect(panel.getByText(/Chọn AAAAAAAA/)).toBeVisible();
        await expect(panel).toContainText("A 3 s / B 3 s");
        await click("Bỏ phiên 1");
        await expect(panel).not.toContainText("Chọn AAAAAAAA");
      }
      if (id === "I02.06") {
        const panel = ui.locator(".key-measurements");
        await expect(panel).toContainText("Ngân thêm theo CC64 1000 ms");
        await panel.locator("summary").press("Enter");
        await expect(panel.getByLabel("MIDI đoạn đàn")).toBeVisible();
        await expect(panel.getByLabel("MIDI đoạn đàn")).toHaveValue("");
        await click("Bỏ dòng 1");
        await expect(panel).not.toContainText("Ngân thêm theo CC64");
      }
      await expect(ui.locator(".notes91 textarea").first()).toHaveValue(
        "QA · thử tiếp tục",
      );
      await expect(
        ui.getByText(d.steps[1].action, { exact: true }),
      ).toBeVisible();
      await expect(ui.getByText(/Đã dùng 0/)).toBeVisible();
      await expect(
        teaching.getByRole("button", { name: "Có hướng dẫn" }),
      ).toHaveAttribute("aria-pressed", "true");
      await click("Tự làm từ đề");
      await expect(ui.getByText(d.steps[1].action)).toHaveCount(0);
      await expect(ui.getByText(d.example)).toHaveCount(0);
      await expect(ui.getByText(d.hints[2])).toHaveCount(0);
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBe(true);
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.screenshot({ path: info.outputPath(id + "-solo.png") });
      expect(denied).toEqual([]);
    },
  );
}

// These four end-to-end flows have dedicated evidence and restart checks in
// selfstudy.spec.ts and independent.spec.ts. Exercise every other lesson here.
const specialized = new Set(["Z01.08", "P02.06", "A01.10", "R05.10"]);
for (const id of files91
  .map((file) => file.slice(0, -5))
  .filter((key) => !specialized.has(key))) {
  test(
    "Solo " + id + " · submit, diagnose, review, restart @pc",
    async ({ page, server }, info) => {
      const ui = page.locator(".self");
      const click = (name: string) =>
        ui.getByRole("button", { name, exact: true }).click();
      const d: DeepLesson = await (
        await page.request.get(server.url + "/api/v1/self/lesson/" + id)
      ).json();
      const outside: string[] = [];
      await page.route("**/*", (r) => {
        if (
          new URL(r.request().url()).origin !== server.url ||
          /ollama|generate|11434|mix-coach/.test(r.request().url())
        ) {
          outside.push(r.request().url());
          return r.abort();
        }
        return r.continue();
      });
      await page.goto(server.url + "/learn/self/" + id);
      await ui.getByLabel("Hồ sơ làm nhạc").fill("qa");
      await ui.getByLabel("Tên dự án").fill("Thử nộp");
      await click("Mở sổ trên máy");
      await click("Sổ đầy đủ");
      await click("Tự làm từ đề");
      if (d.media === "none") {
        // Directory metadata is local only. No audio upload controls in paperwork lessons.
        const files = ui.locator("input[type=file]");
        if (d.measure === "manifest") {
          await expect(files).toHaveCount(1);
          await expect(files).toHaveAttribute("webkitdirectory", "");
          await expect(ui.locator(".manifest91 input[type=file]")).toHaveCount(
            1,
          );
        } else {
          await expect(files).toHaveCount(0);
        }
        await expect(
          ui.locator("input[type=file]:not([webkitdirectory])"),
        ).toHaveCount(0);
        await expect(ui.locator("audio")).toHaveCount(0);
      }
      await ui
        .getByLabel(d.marker, { exact: true })
        .fill(
          d.media === "none" ? "QA · mở lại thư mục thử" : "QA · 0:03 và 0:07",
        );
      await ui.getByLabel(/Sản phẩm · tên/).fill("QA · kiểm luồng");
      await expect(
        ui.getByRole("button", { name: "Nộp bản này" }),
      ).toBeDisabled();
      for (const label of d.evidence)
        await ui
          .getByLabel(label, { exact: true })
          .fill("QA · thử nhánh thiếu thiết bị");
      if (d.participation) {
        const participation = ui.getByRole("combobox", {
          name: /Hình thức tham gia/,
        });
        await expect(participation).toHaveValue("");
        await expect(
          ui.getByRole("button", { name: "Nộp bản này" }),
        ).toBeDisabled();
        await participation.selectOption("scenario");
      }
      if (d.required.includes("A")) {
        await expect(
          ui.getByRole("button", { name: "Nộp bản này" }),
        ).toBeDisabled();
        await ui
          .getByLabel("WAV A", { exact: true })
          .setInputFiles(fixture(false));
        await expect(ui.getByText(/A · 8.00 s/)).toBeVisible();
        if (d.measure === "stereo") {
          await expect(ui.locator(".wave-picker91").first()).toContainText(
            "controlled.wav",
          );
          const panel = ui.locator(".listen91").first();
          const player = ui.getByLabel("Nghe A", { exact: true });
          const chooseMode = (name: string) =>
            panel.getByRole("button", { name, exact: true }).click();
          // Observe the real browser graph using the existing deterministic WAV.
          await page.evaluate(() => {
            const original = AudioContext.prototype.createChannelMerger;
            AudioContext.prototype.createChannelMerger = function (
              count?: number,
            ) {
              const node = original.call(this, count);
              const analyzer = this.createAnalyser();
              node.connect(analyzer);
              const samples = new Float32Array(512);
              Object.assign(window, {
                monitorPeak: () => {
                  analyzer.getFloatTimeDomainData(samples);
                  return Math.max(...samples);
                },
              });
              return node;
            };
          });
          await chooseMode("Mid");
          await player.evaluate(async (el: HTMLAudioElement) => {
            await el.play();
          });
          const peak = () =>
            page.evaluate(() =>
              (
                window as unknown as { monitorPeak: () => number }
              ).monitorPeak(),
            );
          await expect.poll(peak).toBeGreaterThan(0.3);
          await chooseMode("Side");
          await expect.poll(peak).toBeLessThan(0.001);
          await chooseMode("Gốc");
          await expect.poll(peak).toBeGreaterThan(0.3);
          await panel.getByRole("slider").fill("-12");
          await expect.poll(peak).toBeLessThan(0.16);
          await expect.poll(peak).toBeGreaterThan(0.09);
          await player.evaluate((el: HTMLAudioElement) => {
            el.pause();
            el.currentTime = 2;
          });
          await chooseMode("Nhớ điểm A");
          await player.evaluate((el: HTMLAudioElement) => {
            el.currentTime = 5;
          });
          await chooseMode("Nghe lại A từ 2.00 s");
          await expect
            .poll(() =>
              player.evaluate(
                (el: HTMLAudioElement) =>
                  !el.paused && el.currentTime >= 2 && el.currentTime < 4,
              ),
            )
            .toBeTruthy();
          await chooseMode("Trả gốc A · 0 dB");
          await expect(panel.locator("summary")).toContainText("Gốc · 0 dB");
          await click("Dừng nghe");
          await panel.evaluate((el) => el.scrollIntoView({ block: "center" }));
          await page.screenshot({ path: info.outputPath(id + "-monitor.png") });
        }
        if (["A07.01", "R03.06"].includes(id)) {
          expect(d.measure).toBe("levels");
          const levels = ui.locator(".levels91").first();
          await levels.locator("summary").press("Enter");
          await click("Đo mức A");
          await expect(levels).toContainText("Toàn tệp · 0.000–8.000 s");
          await expect(levels).toContainText("3.01 dB");
          await levels.getByLabel("Từ giây").fill("3");
          await click("Đo mức A");
          await expect(levels).toContainText("Đang xem kết quả cũ");
          await expect(
            levels.getByRole("button", { name: "Ghi mức A vào nháp" }),
          ).toBeDisabled();
          await levels.getByLabel("Số giây").fill("2");
          await click("Đo mức A");
          await expect(levels).toContainText("Chỉ đoạn · 3.000–5.000 s");
          await click("Ghi mức A vào nháp");
          await expect(ui.getByText("Mức đã ghi vào sổ")).toBeVisible();
          await levels
            .locator("dl")
            .evaluate((el) => el.scrollIntoView({ block: "center" }));
          await page.screenshot({ path: info.outputPath(id + "-levels.png") });
        }
        if (id === "I08.06") {
          const report = ui.locator(".wave-edges91").first();
          await expect(ui.getByText(/Stereo · PCM_16/).first()).toBeVisible();
          await expect(report).toContainText(
            "Đầu 1 (0.0001 s) · Cuối 0 (0.0000 s)",
          );
          await report.evaluate((el) => el.scrollIntoView({ block: "center" }));
          await page.screenshot({ path: info.outputPath("I08.06-wave.png") });
        }
      }
      if (id === "I05.03") {
        expect(d.measure).toBe("spectrum");
        const panel = ui.locator(".spectra91");
        await panel.locator("summary").press("Enter");
        await click("Đo đoạn A");
        await expect(panel.getByText(/100[.]00% · 441[.]41 Hz/)).toBeVisible();
        const start = panel.getByLabel("Bắt đầu (giây)");
        await start.fill("3");
        await click("Đo đoạn A");
        const button = panel.getByRole("button", {
          name: "Ghi phổ A · 3.000–5.000 s",
        });
        await button.click();
        await expect(button).toBeDisabled();
        await start.fill("6");
        await click("Đo đoạn A");
        await expect(panel.locator("thead th")).toHaveCount(4);
        await start.fill("7");
        await click("Đo đoạn A");
        await expect(panel).toContainText("Kết quả cũ vẫn giữ nguyên");
        await expect(panel.locator("thead th")).toHaveCount(4);
        expect(
          await panel
            .locator(".spectra-scroll")
            .evaluate((el) => el.scrollWidth <= el.clientWidth),
        ).toBe(true);
        await panel
          .locator("table")
          .evaluate((el) => el.scrollIntoView({ block: "center" }));
        await page.screenshot({ path: info.outputPath("I05.03-spectrum.png") });
        await expect(ui.getByText("Phổ đã ghi vào sổ")).toBeVisible();
        await ui
          .getByLabel("WAV A", { exact: true })
          .setInputFiles(fixture(true));
        await expect(ui.getByText("Phổ đã ghi vào sổ")).toHaveCount(0);
        await expect(panel.locator("table")).toHaveCount(0);
      }
      if (d.required.includes("B")) {
        await expect(
          ui.getByText(
            d.media === "triple"
              ? /Nộp WAV A, B và C cùng vùng/
              : /Nộp WAV A và B cùng vùng/,
          ),
        ).toBeVisible();
        await expect(
          ui.getByRole("button", { name: "Nộp bản này" }),
        ).toBeDisabled();
        await ui
          .getByLabel("WAV B", { exact: true })
          .setInputFiles(fixture(true));
        await expect(ui.getByText(/B · 8.00 s/)).toBeVisible();
      }
      if (d.measure === "stereo") {
        const field = ui.getByLabel("WAV A", { exact: true });
        const mono = fixture(false);
        mono.buffer.writeUInt16LE(1, 22);
        mono.buffer.writeUInt32LE(32000, 28);
        mono.buffer.writeUInt16LE(2, 32);
        await field.setInputFiles(mono);
        await expect(
          ui.getByText(/Chọn WAV stereo hai kênh/).first(),
        ).toBeVisible();
        await expect(
          ui.getByRole("button", { name: "Nộp bản này" }),
        ).toBeDisabled();
        await field.setInputFiles(fixture(true));
        await expect(ui.getByText(/Stereo · PCM_16/).first()).toBeVisible();
        const panel = ui.locator(".listen91").first();
        const listen = ui.getByLabel("Nghe A", { exact: true });
        await panel.getByRole("button", { name: "Side", exact: true }).click();
        // Loop only the reversed-polarity region of fixture(true).
        await listen.evaluate(async (el: HTMLAudioElement) => {
          el.currentTime = 4.05;
          el.addEventListener("timeupdate", () => {
            if (!el.paused && el.currentTime >= 4.35) el.currentTime = 4.05;
          });
          await el.play();
        });
        const peak = () =>
          page.evaluate(() =>
            (window as unknown as { monitorPeak: () => number }).monitorPeak(),
          );
        await expect.poll(peak).toBeGreaterThan(0.3);
        await panel.getByRole("button", { name: "Mid", exact: true }).click();
        await expect.poll(peak).toBeLessThan(0.001);
        await click("Dừng nghe");
      }
      if (d.media === "triple") {
        expect(d.objective).toContain("ba phương án");
        await expect(ui.getByText(d.objective!, { exact: true })).toHaveCount(
          2,
        );
        await expect(
          ui.getByText(/nộp hai phương án cho cùng giới hạn/),
        ).toHaveCount(0);
        const submit = ui.getByRole("button", { name: "Nộp bản này" });
        await expect(submit).toBeDisabled();
        const c = ui.getByLabel("WAV C", { exact: true });
        await c.setInputFiles(fixture(false));
        await expect(ui.getByText(/Không nhận được WAV C/)).toBeVisible();
        await expect(submit).toBeDisabled();
        const cut = fixture(false);
        // Zero a region in the existing test vector to distinguish C from A/B.
        cut.buffer.fill(0, 44, 44 + 6400);
        await c.setInputFiles(cut);
        await expect(ui.getByText(/C · 8.00 s/)).toBeVisible();
        await expect(submit).toBeEnabled();
      }
      const revision = ui.getByText(/Đoạn điệp khúc cần mở hơn/);
      if (d.media === "revision") {
        await expect(revision).toHaveCount(0);
        await expect(ui.getByLabel("WAV C", { exact: true })).toHaveCount(0);
      }
      await click("Nộp bản này");
      await expect(ui.getByRole("status")).toContainText("Đã nộp");
      if (d.media === "revision") {
        await expect(revision).toBeVisible();
        await server.restart();
        await page.goto(server.url + "/learn/self/" + id);
        await click("Mở sổ trên máy");
        await click("Sổ đầy đủ");
        await expect(revision).toBeVisible();
        await ui
          .getByLabel(/Hai cách sửa/)
          .fill("QA · đã thử hai hướng, ghi điều mất và lý do loại");
        const c = fixture(false);
        c.buffer.fill(0, 44, 44 + 6400);
        await ui.getByLabel("WAV C", { exact: true }).setInputFiles(c);
        await expect(ui.getByText(/C · 8.00 s/)).toBeVisible();
        const replace = fixture(false);
        replace.buffer.fill(0, 44, 44 + 9600);
        await ui.getByLabel("WAV A", { exact: true }).setInputFiles(replace);
        await expect(revision).toHaveCount(0);
        await expect(ui.getByLabel("WAV C", { exact: true })).toHaveCount(0);
        await expect(ui.getByText(/Hãy nộp cặp mới/)).toBeVisible();
        await ui
          .getByLabel("WAV A", { exact: true })
          .setInputFiles(fixture(false));
        await expect(revision).toBeVisible();
        await ui.getByLabel("WAV C", { exact: true }).setInputFiles(c);
        await expect(ui.getByText(/C · 8.00 s/)).toBeVisible();
      }
      if (["A08.10", "I08.10", "P07.10", "F05.10", "Z02.10"].includes(id)) {
        for (
          let i = 0;
          i < (id === "Z02.10" ? 1 : id === "A08.10" ? 3 : 5);
          i++
        ) {
          await ui.getByText(i + 1 + " · Ghi sản phẩm").click();
          const work = ui
            .locator("details")
            .filter({ hasText: "Mã dự án gốc" })
            .nth(i);
          const fields = work.locator("textarea");
          for (let f = 0; f < (await fields.count()); f++)
            await fields.nth(f).fill("QA-" + i + "-" + f);
        }
      }
      await ui
        .getByRole("combobox", { name: "Quyết định" })
        .selectOption("own");
      await ui.getByLabel(/Lý do chọn/).fill("QA · giữ A khi thiếu căn cứ");
      await ui.getByLabel(/Phép thử loại/).fill("QA · kiểm trên bản khác");
      // F02.06 also asks for "độ chắc chắn" in the listening marker.
      const confidence = ui.getByRole("combobox", {
        name: "Độ chắc chắn",
        exact: true,
      });
      const uncertain = d.media === "none" ? "Cần kiểm thêm" : "Cần nghe thêm";
      await confidence.selectOption({ label: uncertain });
      await expect(confidence).toHaveValue(uncertain);
      await ui.locator(".rubric91 > summary").click();
      const scales = ui.locator(".rubric91 select");
      for (let i = 0; i < d.criteria.length; i++)
        await scales
          .nth(i)
          .selectOption(id === "A06.05" && i === 1 ? "-2" : "2");
      if (id === "A08.10") {
        const fields = ui.getByLabel(/Hướng B · thay đổi/);
        await expect(fields).toHaveCount(3);
        await fields.nth(1).fill(
          await ui
            .getByLabel(/Hướng A · tên bản/)
            .nth(1)
            .inputValue(),
        );
        await expect(
          ui.getByRole("button", { name: "Lưu tự kiểm" }),
        ).toBeDisabled();
        await fields.nth(1).fill("QA · giữ câu chính ở phương án B");
        await click("Lưu nháp");
        await expect(ui.getByRole("status")).toContainText("đã lưu");
        await server.restart();
        await page.goto(server.url + "/learn/self/" + id);
        await click("Mở sổ trên máy");
        await click("Sổ đầy đủ");
        await expect(fields.nth(1)).toHaveValue(
          "QA · giữ câu chính ở phương án B",
        );
      }
      await click("Lưu tự kiểm");
      await expect(ui.getByRole("status")).toContainText("Đã tự kiểm");
      await click("Đề 48 giờ");
      if (d.media === "revision") {
        await expect(revision).toHaveCount(0);
        await expect(ui.getByLabel("WAV C", { exact: true })).toHaveCount(0);
      }
      if (d.participation)
        await expect(
          ui.getByRole("combobox", { name: /Hình thức tham gia/ }),
        ).toHaveValue("");
      await expect(ui.locator(".brief")).toContainText(d.recall);
      for (let i = 1; i <= 3; i++) {
        await click("Gợi ý mức " + i);
        await expect(
          ui.getByText(d.hints[i - 1], { exact: false }).first(),
        ).toBeVisible();
      }
      await click("Lưu nháp");
      await expect(ui.getByRole("status")).toContainText("đã lưu");
      await server.restart();
      await page.goto(server.url + "/learn/self/" + id);
      await click("Mở sổ trên máy");
      await click("Sổ đầy đủ");
      await expect(ui.getByText(/Đã dùng 3/)).toBeVisible();
      await expect(ui.locator(".brief")).toContainText(d.recall);
      await click("Đề 7 ngày");
      await expect(ui.locator(".brief")).toContainText(d.week);
      await expect(ui.getByText(/Đã dùng 0/)).toBeVisible();
      expect(outside).toEqual([]);
    },
  );
}
