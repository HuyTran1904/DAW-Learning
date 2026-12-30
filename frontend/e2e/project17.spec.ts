import { test } from "./server";
import { expect, type Page } from "@playwright/test";

async function start(page: Page, url: string, kind = "demo") {
  await page.goto(url + "/learn/" + kind);
  const ui = page.locator(".work16");
  await ui.getByLabel("Hồ sơ làm nhạc").fill("private-person");
  await ui.getByLabel("Tên dự án").fill("private-title");
  await ui.getByText("Mở hoặc tạo dự án").click();
  await expect(ui.getByText("Đổi dự án")).toBeEnabled();
  return ui;
}
const save = "Lưu phiên bản",
  next = "Lưu và sang bước sau";
for (const button of [next, save])
  for (const lost of [true, false]) {
    test(
      "U05 " + button + (lost ? " response lost" : " no send") + " @pc",
      async ({ page, server }) => {
        const ui = await start(page, server.url);
        const field = ui.getByLabel("Bố cục và mốc");
        await field.fill("0:15 test");
        const sends: string[] = [];
        let count = -1;
        await page.route("**/projects16/save", async (route) => {
          sends.push(route.request().postData()!);
          if (sends.length > 1) return route.continue();
          if (lost) expect((await route.fetch()).ok()).toBe(true);
          const { profile, project, kind } = route.request().postDataJSON();
          const result = await page.request.post(
            server.url + "/api/v1/projects16/read",
            {
              headers: { "x-classroom": "1" },
              data: { profile, project, kind },
            },
          );
          count = (await result.json()).versions.length;
          await route.abort();
        });
        await ui.getByText(button, { exact: true }).click();
        await expect(ui.getByRole("alert")).toContainText("Chưa xác nhận");
        expect(count).toBe(lost ? 1 : 0);
        await expect(field).toHaveValue("0:15 test", { timeout: 1200 });
        await ui.getByText(button, { exact: true }).click();
        await expect(ui.getByRole("status")).toContainText("Đã lưu bản 1");
        expect(sends).toEqual([sends[0], sends[0]]);
        await page.reload();
        await expect(ui.getByText("Lịch sử · 1 phiên bản")).toBeVisible();
        await expect(ui.locator('[aria-current="step"]')).toContainText(
          button === next ? "Tương phản" : "Phát triển ý",
        );
      },
    );
  }
test("U06 edits during pending request @pc", async ({ page, server }) => {
  const ui = await start(page, server.url);
  const field = ui.getByLabel("Bố cục và mốc");
  await field.fill("old");
  let release!: () => void;
  const gate = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route(
    "**/projects16/save",
    async (route) => {
      const response = await route.fetch();
      await gate;
      await route.fulfill({ response });
    },
    { times: 1 },
  );
  await ui.getByRole("button", { name: save, exact: true }).click();
  try {
    await field.fill("new", { timeout: 1600 });
  } finally {
    release();
  }
  await expect(ui.getByRole("status")).toContainText("chưa lưu");
  await expect(field).toHaveValue("new");
  await ui.getByRole("button", { name: save, exact: true }).click();
  await expect(ui.getByRole("status")).toContainText("Đã lưu bản 2");
  await page.reload();
  await expect(field).toHaveValue("new");
});

import { wave24 } from "../src/pcm10";
import type { Locator } from "@playwright/test";
function wav(level = 0.2, duration = 65, f = 200) {
  const pcm = new Float32Array(duration * 44100);
  for (let i = 0; i < pcm.length; i++)
    pcm[i] = level * Math.sin((2 * Math.PI * f * i) / 44100);
  return {
    name: "private.wav",
    mimeType: "audio/wav",
    buffer: Buffer.from(wave24([pcm], 44100)),
  };
}
async function attach(ui: Locator, slot: string, file: ReturnType<typeof wav>) {
  await ui.getByLabel("WAV " + slot, { exact: true }).setInputFiles(file);
  await expect(
    ui.getByRole("button", { name: "Nghe " + slot + " từ mốc" }),
  ).toBeVisible();
  await expect(ui.getByText("Đang đo cục bộ…")).toHaveCount(0);
}
async function commit(ui: Locator, n: number, button = save) {
  await ui.getByText(button, { exact: true }).click();
  await expect(ui.getByRole("status")).toContainText("Đã lưu bản " + n);
}
async function singer(page: Page, url: string) {
  const ui = await start(page, url, "brief");
  await ui.getByLabel("Vai trò của bạn").selectOption("Phối khí");
  await ui.getByLabel("Có hẹn giao").selectOption("Có hẹn");
  await ui.getByText("3 · Chọn hướng").click();
  await ui.getByLabel("Mốc chung của A và B").fill("0:15");
  await ui
    .getByRole("combobox", { name: "Mức nghe", exact: true })
    .selectOption("Đã cân mức");
  await ui.getByLabel("Ưu điểm nghe").fill("quan sát thử");
  await ui.getByLabel("Đánh đổi khi").fill("ghi chú riêng");
  await ui.getByLabel("Quyết định ban đầu").selectOption("Giữ B");
  await attach(ui, "A", wav());
  await attach(ui, "B", wav(0.4));
  await expect(ui.getByText("Gắn nhận xét sau nghe A/B")).toBeDisabled();
  await ui.getByRole("button", { name: /Nghe mốc chuyển/ }).press("Enter");
  await expect(ui.locator(".remaining17")).not.toContainText("A mốc chuyển");
  await ui.getByText("Chuyển sang B").press("Enter");
  await expect(ui.getByText("Gắn nhận xét sau nghe A/B")).toBeEnabled();
  await ui.getByText("Dừng nghe WAV").click();
  await ui.getByText("Gắn nhận xét sau nghe A/B", { exact: false }).click();
  await commit(ui, 1, next);
  await ui.getByText(/Người nghe 1 ·/).click();
  await ui.getByLabel("Phiên bản được nghe · phiếu 1").selectOption("1");
  await ui
    .getByRole("combobox", { name: "So A/B", exact: true })
    .selectOption("Chọn B");
  await ui.getByLabel("Có thể làm ngay").fill("Sửa đuôi vang");
  await commit(ui, 2, next);
  for (const [label, value] of Object.entries({
    "Ký hiệu bản C": "c",
    "Một thay đổi so với": "đuôi",
    "Mốc đã sửa": "0:25",
    "Kết quả nghe lại": "ngắn hơn",
    "Mốc khác": "0:42",
    "Tác dụng phụ nghe": "mất chiều sâu",
    "Vì sao giữ": "cần giữ không gian",
  }))
    await ui.getByLabel(label).first().fill(value);
  await ui.getByLabel("Quyết định sau sửa").selectOption("Quay lại B");
  await attach(ui, "C", wav(0.3));
  await ui.getByRole("button", { name: /Nghe mốc sửa/ }).press("Enter");
  await expect
    .poll(() =>
      ui
        .locator("audio")
        .first()
        .evaluate((node) => (node as HTMLAudioElement).currentTime),
    )
    .toBeGreaterThanOrEqual(25);
  await expect(ui.locator(".remaining17")).not.toContainText("B mốc sửa");
  await ui.getByText("Chuyển sang C").press("Enter");
  await expect(ui.locator(".remaining17")).not.toContainText("C mốc sửa");
  await expect(ui.getByText("Gắn nhận xét sau nghe C")).toBeDisabled();
  await ui.getByText(/Nghe đối chứng/).press("Enter");
  await expect(ui.locator(".remaining17")).not.toContainText("B đối chứng");
  await ui.getByText("Chuyển sang C").press("Enter");
  await expect
    .poll(() =>
      ui
        .locator("audio")
        .last()
        .evaluate((node) => (node as HTMLAudioElement).currentTime),
    )
    .toBeGreaterThanOrEqual(42);
  await expect(ui.getByText("Gắn nhận xét sau nghe C")).toBeEnabled();
  await ui.getByText("Dừng nghe WAV").click();
  await ui.getByText("Gắn nhận xét sau nghe C").click();
  await commit(ui, 3);
  return ui;
}
test("U02 U03 U11 separate the decision, C and the handoff @pc", async ({
  page,
  server,
}) => {
  test.setTimeout(90000);
  page.setDefaultTimeout(5500);
  const ui = await singer(page, server.url);
  for (const text of ["giọng thật", "không giọng", "stems", "bản có giọng"])
    await expect(ui.getByRole("note")).toContainText(text);
  await expect(ui.getByText(/C so với B của bản 1/)).toBeVisible();
  await page.reload();
  await attach(ui, "C", { ...wav(0.3), name: "copy.wav" });
  await expect(ui.getByText(save, { exact: true })).toBeDisabled();
  await attach(ui, "C", wav(0.35));
  await expect(ui.getByText(/Cần nghe lại C/)).toBeVisible();
  await expect(
    ui.getByText(/A\/B · nhận xét tự ghi sau nghe ở bản 1/),
  ).toBeVisible();
  await commit(ui, 4);
  await page.reload();
  await expect(ui.getByText(/Người nghe 1 · Bản 1/)).toBeVisible();
  await attach(ui, "B", wav(0.6));
  await expect(ui.getByText("Kiểm lại A/B 0:15")).toBeVisible();
  await commit(ui, 5);
  await ui.getByText(/Lịch sử · 5/).click();
  await ui
    .getByRole("combobox", { name: "Xem lại", exact: true })
    .selectOption("3");
  await ui.getByText("Dùng làm nháp mới").click();
  await expect(ui.getByText("Kiểm lại A/B 0:15")).toBeVisible();
  await commit(ui, 6);
  await expect(ui.getByText(/Lịch sử · 6/)).toBeVisible();
});

async function blind(ui: Locator) {
  await ui.getByRole("button", { name: "Nghe ẩn tên" }).click();
  const dialog = ui.getByRole("dialog");
  await expect(dialog).toBeVisible();
  await expect(dialog).not.toContainText(
    /private|RMS|dBFS|1 =|2 =|WAV|Giữ [AB]/,
  );
  await expect(dialog.locator("svg, audio, img")).toHaveCount(0);
  for (const i of [1, 2]) {
    await dialog.getByText("Nghe phương án " + i).press("Enter");
    await expect
      .poll(() =>
        ui
          .locator("audio")
          .evaluateAll((nodes) =>
            nodes.length
              ? nodes.filter((a) => !(a as HTMLAudioElement).paused).length
              : 1,
          ),
      )
      .toBe(1);
    if (await ui.locator("audio").count())
      await expect(ui.locator(".wave17[data-active=true]")).toHaveCount(1);
    else await expect(ui.locator("[data-here=true]")).toHaveCount(1);
  }
  await dialog.getByRole("combobox").selectOption("Chưa phân biệt được");
  await dialog.getByRole("textbox").fill("Chưa tách rõ ở cuối câu");
  await dialog.getByText("Hiện hai bản và ghi vào nháp").click();
  await expect(dialog.getByText(/1 = [ABC] · 2 = [ABC]/)).toBeVisible();
  await dialog.getByText("Về bài đang làm").click();
}
test("U08 U09 U10 compare actual audio, switch and stop @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(80000);
  const ui = await start(page, server.url);
  await ui
    .getByLabel("WAV A", { exact: true })
    .setInputFiles({ ...wav(0.1, 1), buffer: Buffer.from("invalid") });
  await expect(ui.getByRole("alert")).toContainText("PCM");
  await attach(ui, "A", wav());
  await attach(ui, "B", wav(0.4));
  await ui.getByText("Mức nghe và số đo vùng chọn").click();
  await ui.getByText("Cân thử theo RMS").click();
  await expect(ui.getByLabel("Mức B ·")).toHaveValue("0.5");
  await ui.getByLabel("Mốc phát chung").fill("0:12");
  await ui.getByLabel("Độ dài vùng").fill("2");
  await ui.getByLabel("Lặp vùng").check();
  await ui.getByText("Nghe A từ mốc").press("Enter");
  const times = () =>
    ui.locator("audio").evaluateAll((nodes) =>
      nodes.map((x) => {
        const a = x as HTMLAudioElement;
        return a.paused ? -1 : a.currentTime;
      }),
    );
  await expect.poll(async () => (await times())[0]).toBeGreaterThan(12.35);
  await ui.getByText("Chuyển sang B").press("Enter");
  await expect.poll(async () => (await times())[1]).toBeGreaterThan(12.3);
  for (const slot of "ABABA")
    await ui.getByText("Chuyển sang " + slot).press("Enter");
  await page.waitForTimeout(2300);
  const t = await times();
  expect(t[0]).toBeGreaterThanOrEqual(12);
  expect(t[0]).toBeLessThan(14.1);
  expect(t[1]).toBe(-1);
  await ui.locator(".room17").screenshot({ path: info.outputPath("room.png") });
  await ui.getByText("Dừng nghe WAV").click();
  await blind(ui);
  await ui.getByLabel("Mốc phát chung").fill("0:22");
  await blind(ui);
  await commit(ui, 1);
  await ui.getByText("Nghe B từ mốc").click();
  const player = await ui.locator("audio").last().elementHandle();
  await ui.getByText("← Hôm nay").click();
  await expect(page.locator(".study10")).toBeVisible();
  expect(await player!.evaluate((e) => (e as HTMLAudioElement).paused)).toBe(
    true,
  );
  await page.goBack();
  await expect(ui.getByText(/Chỉ còn số đo/)).toHaveCount(2);
  await attach(ui, "B", wav(0));
  await attach(ui, "A", wav(0.2, 0.12));
  await ui.getByText("Mức nghe và số đo vùng chọn").click();
  await expect(ui.getByText("Cân thử theo RMS")).toBeDisabled();
  await expect(ui).not.toContainText("NaN");
});

test("U01 U10 first offline clap variation, answer, second attempt @pc", async ({
  page,
  server,
}, info) => {
  const ui = await start(page, server.url, "try");
  await ui.getByLabel("Vỗ ở phách 4").press("Space");
  await commit(ui, 1);
  await page.reload();
  await expect(ui.getByLabel("Vỗ ở phách 4")).toHaveAttribute(
    "aria-pressed",
    "false",
  );
  await blind(ui);
  await commit(ui, 2);
  await page.reload();
  await ui.getByText("Ghi chép lượt ẩn tên trước").click();
  await expect(ui).toContainText("Ô 4 · phách 4 ·");
  await ui.getByLabel("Vỗ ở phách 4").press("Space");
  await ui.getByLabel("Vỗ ở phách 2").press("Space");
  await blind(ui);
  await commit(ui, 3);
  await ui.locator(".measure16").scrollIntoViewIfNeeded();
  await page.screenshot({ path: info.outputPath("beat17.png") });
  await expect(ui).not.toContainText("đã đo WAV");
});
test("U09 late result cannot replace a newer file or a new notebook @pc", async ({
  page,
  server,
}) => {
  const ui = await start(page, server.url);
  let release!: () => void;
  const gate = new Promise<void>((resolve) => (release = resolve));
  await page.route(
    "**/self/wave?slot=A",
    async (r) => {
      const response = await r.fetch();
      await gate;
      await r.fulfill({ response }).catch(() => {});
    },
    { times: 1 },
  );
  await ui.getByLabel("WAV A", { exact: true }).setInputFiles(wav(0.2, 61));
  await expect(ui.getByText("Đang đo cục bộ…")).toBeVisible();
  try {
    await attach(ui, "A", wav(0.3, 65));
  } finally {
    release();
  }
  await expect(ui.locator(".source17").first()).toContainText("65.00");
  await commit(ui, 1);
  await ui.getByText("Đổi dự án").click();
  await ui.getByLabel("Hồ sơ làm nhạc").fill("new-user");
  await ui.getByText("Mở hoặc tạo dự án").click();
  await expect(ui).toContainText("new-user / private-title");
  await expect(ui.locator("audio")).toHaveCount(0);
  await expect(ui).not.toContainText("65.00");
});

import { execFileSync } from "node:child_process";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { readFile } from "node:fs/promises";
test("U12 private by default, clean offline ZIP and wrong file @pc", async ({
  page,
  server,
  context,
}, info) => {
  test.setTimeout(90000);
  const ui = await singer(page, server.url);
  await ui.getByText("6 · Portfolio").click();
  for (const [label, value] of Object.entries({
    "Mục tiêu": "<script>window.x=1</script>",
    "Vai trò": "Phối",
    "Vấn đề nghe được": "Chữ cuối",
    "Điều đã thay đổi": "Bớt vang",
    "Mốc đối chiếu": "0:25 và 0:42",
    "Kết quả và quyết định": "Chọn B",
    "Điều còn hạn chế": "Chưa thử với giọng thật",
  }))
    await ui.getByLabel("Công khai · " + label, { exact: true }).fill(value);
  await expect(ui.getByText("Xuất HTML văn bản")).toHaveCount(0);
  await commit(ui, 4);
  const preview = ui.locator("iframe");
  const text = await preview.getAttribute("srcdoc");
  const download = page.waitForEvent("download");
  await ui.getByText("Xuất HTML văn bản").click();
  const raw = await readFile(await (await download).path(), "utf-8");
  expect(raw).toBe(text);
  expect(raw).toContain("&lt;script&gt;");
  expect(raw).toContain("Dự án mô phỏng");
  expect(raw).not.toMatch(
    /<script|<audio|private|ghi chú riêng|[a-f0-9]{64}|Chọn B ·/i,
  );
  await ui.getByLabel("Kèm âm thanh").check();
  const zip = ui.getByText("Xuất ZIP cục bộ");
  await expect(zip).toBeDisabled();
  const before = ui.getByLabel("Gắn lại WAV B"),
    after = ui.getByLabel("Gắn lại WAV C");
  await before.setInputFiles(wav(0.2));
  await expect(ui.getByRole("alert")).toContainText("không khớp");
  const b = wav(0.4);
  const meta = Buffer.from("JUNK\x0c\x00\x00\x00PRIVATE_NAME", "binary");
  b.buffer = Buffer.concat([
    b.buffer.subarray(0, 36),
    meta,
    b.buffer.subarray(36),
  ]);
  b.buffer.writeUInt32LE(b.buffer.length - 8, 4);
  await before.setInputFiles(b);
  await ui.getByLabel("Tôi có quyền chia sẻ bản B").check();
  await after.setInputFiles(wav(0.3));
  await expect(zip).toBeDisabled();
  await ui.getByLabel("Tôi có quyền chia sẻ bản C").check();
  await expect(zip).toBeEnabled();
  const frame = preview.contentFrame();
  await expect(frame.locator("audio")).toHaveCount(2);
  await expect(frame.getByText("Dự án mô phỏng")).toBeVisible();
  await frame
    .locator("audio")
    .first()
    .evaluate(async (node) => {
      const el = node as HTMLAudioElement;
      el.muted = true;
      await el.play();
      el.pause();
    });
  await frame.getByText("Dự án mô phỏng").scrollIntoViewIfNeeded();
  await preview.scrollIntoViewIfNeeded();
  await page.screenshot({ path: info.outputPath("preview.png") });
  const pending = page.waitForEvent("download");
  await zip.click();
  const output = info.outputPath("unpacked");
  execFileSync(
    process.platform === "win32"
      ? ".venv/Scripts/python.exe"
      : ".venv/bin/python",
    [
      "-c",
      `import sys,zipfile,wave
with zipfile.ZipFile(sys.argv[1]) as archive:
    assert archive.namelist()==["index.html","before.wav","after.wav"]
    assert archive.testzip() is None
    for name in archive.namelist():
        assert b"PRIVATE_NAME" not in archive.read(name)
        if name.endswith(".wav"):
            assert archive.read(name)[36:40]==b"data"
    archive.extractall(sys.argv[2])`,
      await (await pending).path(),
      output,
    ],
    { cwd: process.env.DAW_TEST_ROOT || ".." },
  );
  const viewer = await context.newPage();
  await context.setOffline(true);
  await viewer.goto(pathToFileURL(join(output, "index.html")).href);
  await expect(viewer.locator("script")).toHaveCount(0);
  await expect(viewer.locator("audio")).toHaveCount(2);
  for (const a of await viewer.locator("audio").all()) {
    await a.evaluate(async (node) => {
      const el = node as HTMLAudioElement;
      el.muted = true;
      await el.play();
      el.pause();
    });
    expect(
      await a.evaluate((node) => (node as HTMLAudioElement).duration),
    ).toBeCloseTo(65, 2);
  }
  await expect(viewer.getByText("Chọn B")).toBeVisible();
});

import { chromium } from "@playwright/test";
import { mkdir, writeFile } from "node:fs/promises";
for (const percent of [100, 125, 150, 200])
  test(
    "U13 keyboard, blocked media, focus and Edge zoom " + percent + " @pc",
    async ({ server }, info) => {
      test.setTimeout(60000);
      const profile = info.outputPath("profile");
      await mkdir(join(profile, "Default"), { recursive: true });
      await writeFile(
        join(profile, "Default", "Preferences"),
        JSON.stringify({
          partition: {
            default_zoom_level: { x: Math.log(percent / 100) / Math.log(1.2) },
          },
        }),
      );
      const context = await chromium.launchPersistentContext(profile, {
        channel: "msedge",
        headless: true,
        viewport: null,
        args: ["--disable-gpu", "--window-size=1920,1080"],
      });
      try {
        const page = context.pages()[0];
        await page.goto(server.url + "/learn/demo");
        expect(await page.evaluate(() => devicePixelRatio)).toBeCloseTo(
          percent / 100,
          2,
        );
        const ui = page.locator(".work16");
        await ui.getByLabel("Hồ sơ làm nhạc").focus();
        await page.keyboard.type("zoom");
        await page.keyboard.press("Tab");
        await page.keyboard.type("room");
        await page.keyboard.press("Tab");
        await page.keyboard.press("Enter");
        await expect(ui.getByText("Đổi dự án")).toBeEnabled();
        for (const slot of ["A", "B"]) {
          const file = ui.getByLabel("WAV " + slot, { exact: true });
          // Register Edge's chooser interception before focusing the input.
          const chooser = page.waitForEvent("filechooser", { timeout: 10000 });
          await file.focus();
          await expect(file).toBeFocused();
          await file.press("Enter");
          await (await chooser).setFiles(wav(slot === "A" ? 0.2 : 0.4, 3));
          await expect(ui.getByText("Nghe " + slot + " từ mốc")).toBeEnabled();
        }
        await ui.getByLabel("Mốc phát chung").focus();
        await page.keyboard.type("0:01");
        await ui.getByText("Nghe A từ mốc").press("Enter");
        await expect(ui.locator(".wave17[data-active=true]")).toHaveCount(1);
        await ui.getByText("Chuyển sang B").press("Enter");
        await ui.getByText("Dừng nghe WAV").press("Enter");
        await page.evaluate(() => {
          HTMLMediaElement.prototype.play = () =>
            Promise.reject(new DOMException("test", "NotAllowedError"));
        });
        await ui.getByText("Nghe B từ mốc").press("Enter");
        await expect(ui.getByRole("alert")).toContainText(
          "Kiểm tra loa Windows",
        );
        await expect(ui.getByLabel("Mốc phát chung")).toHaveValue("0:01");
        await ui.getByText(save, { exact: true }).focus();
        await page.keyboard.press("Shift+Tab");
        await page.keyboard.press("Tab");
        const button = ui.getByText(save, { exact: true });
        await expect(button).toBeFocused();
        await expect(button).toBeInViewport({ ratio: 1 });
        expect(
          await button.evaluate((el) => getComputedStyle(el).outlineStyle),
        ).toBe("solid");
        expect(
          await page.evaluate(
            () => document.documentElement.scrollWidth - innerWidth,
          ),
        ).toBeLessThanOrEqual(1);
        const session = await context.newCDPSession(page);
        const shot = await session.send("Page.captureScreenshot", {
          format: "png",
          fromSurface: true,
        });
        await writeFile(
          info.outputPath("keyboard-" + percent + ".png"),
          Buffer.from(shot.data, "base64"),
        );
        await page.keyboard.press("Enter");
        await expect(ui.getByRole("status")).toContainText("Đã lưu bản 1");
      } finally {
        await context.close();
      }
    },
  );

test("U04 U09 demo aligns different starts, binds current region and schedules one review @pc", async ({
  page,
  server,
}) => {
  test.setTimeout(60000);
  const ui = await start(page, server.url);
  await ui.getByText("3 · Kết bài").click();
  await ui.getByLabel("Ký hiệu bản A").fill("var-a");
  await ui.getByLabel("Mốc nghe trong bản A").fill("0:12");
  await commit(ui, 1);
  await ui.getByText("5 · Sửa và chọn").click();
  await ui.getByLabel("Một thay đổi ở bản B").fill("Bỏ lớp đệm");
  await ui.getByLabel("Quyết định").selectOption("Giữ A");
  await ui.getByLabel("Lý do và mốc kiểm lại").fill("Mở lại trước câu");
  await ui.getByLabel("Tác dụng phụ nghe được").fill("Chỗ dẫn thiếu nhịp");
  await attach(ui, "A", wav());
  await attach(ui, "B", wav(0.3));
  await ui.getByText("Căn cùng câu nhạc", { exact: false }).click();
  const offset = ui.getByLabel("Mốc riêng B");
  await offset.fill("1:05");
  const bind = ui.getByText("Gắn nhận xét sau nghe A/B");
  await expect(bind).toBeDisabled();
  await ui.getByText(/Nghe mốc chuyển/).press("Enter");
  await expect(ui.getByRole("alert")).toContainText("nằm ngoài");
  await offset.fill("0:21");
  await ui.getByText(/Nghe mốc chuyển/).press("Enter");
  await expect(ui.locator(".remaining17")).not.toContainText("A mốc chuyển");
  await ui.getByText("Chuyển sang B").press("Enter");
  await expect(bind).toBeEnabled();
  const aligned = await ui
    .locator("audio")
    .evaluateAll((nodes) =>
      nodes.map((a) => (a as HTMLAudioElement).currentTime),
    );
  expect(aligned[0]).toBeGreaterThan(12);
  expect(aligned[1]).toBeGreaterThan(21);
  expect(Math.abs(aligned[1] - aligned[0] - 9)).toBeLessThan(1.2);
  await ui.getByText("Dừng nghe WAV").click();
  await bind.click();
  await commit(ui, 2);
  await page.reload();
  await expect(offset).toHaveValue("0:21");
  await expect(
    ui.getByText(/A\/B · nhận xét tự ghi sau nghe ở bản 2/),
  ).toBeVisible();
  await ui.getByText("Ôn sau 48 giờ").click();
  await page.getByText(/Tự làm nhạc · .*bài ôn đến ngày này/).click();
  const reminder = page.getByRole("link", {
    name: /Đề thử lại · private-title · 48 giờ/,
  });
  await expect(reminder).toHaveCount(1);
  await reminder.click();
  await expect(ui.getByLabel("Một thay đổi ở bản B")).toHaveValue("Bỏ lớp đệm");
});
test("U11 delivery comparison flags a renamed copy @pc", async ({
  page,
  server,
}) => {
  const ui = await start(page, server.url, "brief");
  await ui.getByText("3 · Chọn hướng").click();
  await ui.getByLabel("Mốc chung của A và B").fill("0:25");
  await ui
    .getByRole("combobox", { name: "Mức nghe", exact: true })
    .selectOption("Đã cân mức");
  await ui.getByLabel("Ưu điểm nghe").fill("ghi chú A");
  await ui.getByLabel("Đánh đổi khi").fill("ghi chú B");
  await ui.getByLabel("Quyết định ban đầu").selectOption("Giữ A");
  await commit(ui, 1, next);
  await ui.getByText("5 · Giao bản C").click();
  await ui.getByText("Đối chiếu hai tệp giao trên máy").click();
  const inputs = ui.locator("details .pick17 input");
  await inputs.first().setInputFiles(wav());
  await expect(inputs.last()).toBeEnabled();
  await inputs.last().setInputFiles({ ...wav(), name: "renamed.wav" });
  await expect(ui.getByRole("note")).toContainText("trùng nội dung");
  await commit(ui, 2);
  await page.reload();
  await expect(ui.getByRole("note")).toContainText("trùng nội dung");
});
