import { test } from "./server";
import { execFileSync } from "node:child_process";
import { join } from "node:path";
import { expect } from "@playwright/test";

test("T01 T02 session in the right book and bar without MIDI @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(75000);
  const bad: string[] = [];
  page.on("pageerror", (e) => bad.push(e.message));
  await page.route("**/*", (r) => {
    const u = new URL(r.request().url());
    if (u.origin !== server.url || /gemini|ollama/.test(u.pathname)) {
      bad.push(u.pathname);
      return r.abort();
    }
    return r.continue();
  });
  await page.goto(server.url + "/today");
  await page.getByLabel("Thời gian buổi học").selectOption("10");
  await page.screenshot({ path: info.outputPath("today.png") });
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.screenshot({ path: info.outputPath("today1440.png") });
  await page.getByText("Bắt đầu buổi học", { exact: true }).press("Enter");
  const w = page.locator(".fd");
  const cell = w.getByRole("button", { name: "Ô 4", exact: true });
  await expect(cell).toBeEnabled();
  await w.getByText(/Buổi học · 10 phút/).click();
  await w.getByLabel("Thời lượng gợi ý").selectOption("25");
  await cell.press("Enter");
  await w.getByLabel("Kick 1", { exact: true }).press("Enter");
  await w.getByText("Nghe bốn ô đầu").press("Enter");
  await page.keyboard.press("Escape");
  await w.getByRole("button", { name: "Lưu nháp", exact: true }).press("Enter");
  await expect(w.getByText(/Đã lưu nháp/)).toBeVisible();
  const next = await page.context().newPage();
  await page.close();
  await next.goto(server.url + "/today");
  await expect(next.getByLabel("Thời gian buổi học")).toHaveValue("25");
  await next.getByText(/Vì sao mình học bài này.*Cuối buổi/).click();
  await next
    .locator(".sessionFocus")
    .getByText("Nghe sau", { exact: true })
    .click();
  await expect(
    next.locator(".sessionFocus").getByText("Sau · bản 1"),
  ).toBeVisible();
  await next.getByText("Dừng so", { exact: true }).click();
  await next.getByText("Tiếp tục buổi học", { exact: true }).press("Enter");
  await expect(
    next.getByRole("button", { name: "Ô 4", exact: true }),
  ).toHaveAttribute("aria-pressed", "true");
  await expect(next.getByLabel("Kick 1", { exact: true })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  expect(bad).toEqual([]);
});

test("T02 older snapshot stays independent when the notebook advances @pc", async ({
  page,
  server,
}) => {
  test.setTimeout(60000);
  const w = page.locator(".fd");
  await page.goto(server.url + "/learn/foundation/piece");
  const switchTo = async (profile: string, project: string) => {
    await w.getByText(/^Sổ ·/).first().click();
    await w.getByLabel("Hồ sơ luyện").fill(profile);
    await w.getByLabel("Tác phẩm", { exact: true }).fill(project);
    await w.getByText("Mở sổ này").click();
    await expect(
      w.getByText("Sổ · " + profile + " / " + project),
    ).toBeVisible();
  };
  for (const [user, project, n] of [
    ["Mai", "B", 1],
    ["Nam", "A", 2],
    ["Mai", "A", 4],
  ] as const) {
    await switchTo(user, project);
    const cell = w.getByRole("button", { name: "Ô " + n, exact: true });
    await expect(cell).toBeEnabled();
    await cell.click();
    await w.getByLabel("Kick 1", { exact: true }).click();
    await w.getByRole("button", { name: "Lưu nháp", exact: true }).click();
    await expect(w.getByText(/Đã lưu nháp/)).toBeVisible();
  }
  await w.getByText("Viết câu", { exact: true }).click();
  await page.goto(server.url + "/today");
  execFileSync(
    process.platform === "win32"
      ? ".venv/Scripts/python.exe"
      : ".venv/bin/python",
    [
      "-c",
      `from pathlib import Path
import sys,time
from tests.test_foundation_journal import write
from api.foundation_journal import journal
root=Path(sys.argv[1])
assert root.name.startswith("daw-react-")
for i in (1,2):
    w=write(i).model_copy(update={"profile":"mai","project":"a"})
    r=journal(root/"test.sqlite3",w,int(time.time())-3*86400+i)
assert r[1].due < time.time()`,
      server.libraryRoot,
    ],
    { cwd: process.env.DAW_TEST_ROOT || ".." },
  );
  const book = { profile: "Mai", project: "A" };
  await page.evaluate(async (book) => {
    async function send(method: string, data: object) {
      const r = await fetch("/api/v1/foundation/piece", {
        method,
        headers: { "Content-Type": "application/json", "x-classroom": "1" },
        body: JSON.stringify(data),
      });
      if (!r.ok) throw Error(String(r.status));
      return r.json();
    }
    const take = (await send("POST", book))[0];
    await send("PUT", {
      ...book,
      operation: crypto.randomUUID(),
      revision: 1,
      submitted: false,
      data: { ...take.data, cursor: 6 },
    });
  }, book);
  await page.reload();
  await expect(page.getByText(/Sổ đã đổi/)).toBeVisible();
  await page.getByText(/Vì sao mình học bài này.*Cuối buổi/).click();
  await page.getByText(/Ôn ngắn rồi trở về đúng ô/).click();
  await w.getByText("Hoãn 24 giờ").click();
  await expect(w.getByText("Hoãn 24 giờ")).toHaveCount(0);
  await w.getByText(/Về A · bản 1 · ô 4/).click();
  await expect(w.getByText(/Tiếp tục bản 1 · ô 4/)).toBeVisible();
  await page.goto(server.url + "/today");
  await page.getByText("Tiếp tục buổi học", { exact: true }).click();
  await expect(
    w.getByRole("button", { name: "Ô 4", exact: true }),
  ).toHaveAttribute("aria-pressed", "true");
  await expect(w.getByText("Viết câu", { exact: true })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await expect(w.getByText("Mai / A", { exact: true })).toBeVisible();
  await expect(w.getByText(/Tiếp tục bản 1 · ô 4/)).toBeVisible();
});

test("T03 T04 six skills lead to live drills and production @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(120000);
  page.setDefaultTimeout(9000);
  for (let i = 0; i < 6; i++) {
    await page.goto(server.url + "/learn/foundation/practice");
    const w = page.locator(".fd");
    await w.getByText("Sáu bài thử ngắn").press("Enter");
    await w.getByLabel("Kỹ năng muốn thử").selectOption(String(i));
    await w.getByRole("link", { name: "Đề tự làm" }).press("Enter");
    if (i < 3) {
      await expect(page).toHaveURL(/seed=2\d{3}/);
      await expect(
        w.getByRole("heading", { name: /^Đang kiểm tra ·/ }),
      ).toBeVisible();
    } else {
      await w.getByText(/Dùng bài thử thay nháp/).click();
      if (i === 3) await w.getByText("Nghe chậm hai vế").click();
      if (i === 4) await w.getByText("Nghe qua ô 4 → 5").click();
      if (i === 5) await expect(w.getByText(/Có một fader/)).toBeVisible();
      await page.keyboard.press("Escape");
      await page.screenshot({ path: info.outputPath("trial" + i + ".png") });
    }
  }
});

import { pcmWave } from "../src/pcm10";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
const studio = "/learn/foundation/production";
function signal(
  n: number,
  frames = 48000,
  channels = 2,
  rate = 48000,
  bits: 16 | 24 = 24,
  name = "same.wav",
) {
  const l = Float32Array.from(
      { length: frames },
      (_, i) => 0.1 * Math.sin(i * n * 0.033),
    ),
    r = l.map((x) => x * 0.7);
  return {
    name,
    mimeType: "audio/wav",
    buffer: Buffer.from(pcmWave(channels === 1 ? [l] : [l, r], rate, bits)),
  };
}

test.describe("T05 T06 T07 clean library", () => {
  test.describe.configure({ mode: "serial" });
  let data: Buffer;
  test("export matching filenames, shared stem and draft @pc", async ({
    page,
    server,
  }, info) => {
    test.setTimeout(65000);
    await page.goto(server.url + studio);
    const w = page.locator(".fd");
    const load = async (i: number) => {
      await w.getByLabel("Dùng WAV riêng").setInputFiles(signal(i));
      await expect(w.getByText(/RMS kênh đầu/).first()).toBeVisible();
      await w.getByText("Kiểm bản giao", { exact: true }).click();
      if (i === 1) {
        await w.getByLabel(/Giao cả stem/).check();
        await w.getByLabel("drums.wav").check();
      }
      await w.getByText("Kết xuất và đo lại").click();
      await expect(w.getByText(/Đã đọc WAV/)).toBeVisible();
      await w
        .getByLabel("Nhập các stem")
        .setInputFiles({ ...signal(4), name: "drums.wav" });
      await expect(w.getByText(/Nghe drums.wav/)).toBeVisible();
      await w.getByText("Lưu phiên bản", { exact: true }).click();
      await expect(
        w.getByText("Đã lưu bản " + i, { exact: true }),
      ).toBeVisible();
      await w.getByText("Yêu cầu", { exact: true }).click();
    };
    await load(1);
    await load(2);
    await w.getByRole("button", { name: "Tốt nghiệp", exact: true }).click();
    await w.getByLabel("Chốt bản giao").selectOption("1");
    await w.getByRole("button", { name: "Yêu cầu", exact: true }).click();
    await w.getByLabel("Đo tham khảo").setInputFiles(signal(3));
    await expect(w.getByText("Nghe tham khảo")).toBeVisible();
    await w.getByText("Mang dự án kèm âm thanh").click();
    await w.getByText("Kiểm kê dự án").click();
    const area = w.locator(".study-pack");
    await expect(area.getByText(/Tìm thấy 4 \/ 4/)).toBeVisible();
    await expect(area.getByRole("checkbox", { checked: true })).toHaveCount(0);
    for (const x of await area.getByRole("checkbox").all())
      if (!(await x.locator("..").innerText()).includes("Tham khảo"))
        await x.check();
    await page.screenshot({ path: info.outputPath("pack.png") });
    const pending = page.waitForEvent("download");
    await area.getByText(/Xuất gói học · bỏ 1/).press("Enter");
    data = readFileSync((await (await pending).path())!);
    expect(
      data.subarray(68, 68 + data.readUInt32LE()).toString(),
    ).not.toContain("same.wav");
  });
  test("import, reject, reattach and reopen @pc", async ({ page, server }) => {
    test.setTimeout(60000);
    await page.goto(server.url + studio);
    const w = page.locator(".fd");
    const panel = w.locator(".study-pack");
    await panel.locator("summary").click();
    const read = async (buffer = data) =>
      panel.getByLabel("Nhập bản sao").setInputFiles({
        name: "x.dawlearn",
        mimeType: "application/octet-stream",
        buffer,
      });
    const corrupt = Buffer.from(data);
    corrupt[corrupt.length - 1] ^= 1;
    await read(corrupt);
    await expect(panel.getByText(/WAV bị hỏng/)).toBeVisible();
    await read(data.subarray(0, -5));
    await expect(panel.getByText(/Thiếu hoặc thừa/)).toBeVisible();
    const header = data.subarray(68, 68 + data.readUInt32LE()).toString();
    const invalid = Buffer.from(header.replace("audio/", "../xy/"));
    await read(
      Buffer.concat([
        data.subarray(0, 4),
        Buffer.from(createHash("sha256").update(invalid).digest("hex")),
        invalid,
        data.subarray(68 + invalid.length),
      ]),
    );
    await expect(panel.getByText(/Đường dẫn lạ/)).toBeVisible();
    const waiting = page.waitForRequest((r) => r.url().includes("/self/wave?"));
    let release!: () => void;
    const barrier = new Promise<void>((resolve) => {
      release = resolve;
    });
    await page.route(
      "**/self/wave?*",
      async (r) => {
        await barrier;
        await r.continue().catch(() => {});
      },
      { times: 1 },
    );
    await read();
    await waiting;
    try {
      await panel.getByText("Hủy tác vụ").click();
    } finally {
      release();
    }
    await expect(panel.getByText(/Đã hủy/)).toBeVisible();
    await read();
    await panel.getByText("Hủy nhập").click();
    await expect(panel.getByText(/Đã hủy/)).toBeVisible();
    expect(
      await page.evaluate(
        async () =>
          (await indexedDB.databases()).filter(
            (x) => x.name === "local-production-media",
          ).length,
      ),
    ).toBe(0);
    const copies = new Set<string>();
    for (let i = 0; i < 2; i++) {
      await read();
      await expect(panel.getByText(/thiếu 1 WAV/)).toBeVisible();
      await panel.getByText("Tạo sổ riêng").press("Enter");
      const link = panel.getByRole("link", { name: /Mở bản sao/ });
      copies.add(await link.innerText({ timeout: 6000 }));
    }
    expect(copies.size).toBe(2);
    await panel.getByRole("link", { name: /Mở bản sao/ }).click();
    await expect(w.getByText(/Khôi phục từ nháp/)).toBeVisible();
    await w.getByRole("button", { name: "Tốt nghiệp", exact: true }).click();
    await expect(w.getByLabel("Chốt bản giao")).toHaveValue("1");
    await w.getByRole("button", { name: "Yêu cầu", exact: true }).click();
    await w.getByText("Nghe tham khảo").click();
    await expect(w.getByText(/Chọn lại tệp nguồn/)).toBeVisible();
    await panel.locator("summary").click();
    await panel.getByText("Kiểm kê dự án").click();
    const input = panel.getByLabel("Nối WAV");
    await input.setInputFiles(signal(9));
    await expect(panel.getByText(/Khác dữ liệu/)).toBeVisible();
    await input.setInputFiles(signal(3));
    await expect(panel.getByText(/Tìm thấy 4 \/ 4/)).toBeVisible();
    await server.restart();
    await page.reload();
    await w.getByText("Nghe tham khảo").click();
    await expect(w.getByText(/Tham khảo · 1.00/)).toBeVisible();
    await w.getByLabel("Phiên bản đối chiếu").selectOption("1");
    for (const k of ["A", "B"]) {
      await w
        .getByText(new RegExp("Nghe " + k + "$"))
        .first()
        .click();
      await expect(w.getByText(new RegExp("^" + k + " · 1.00"))).toBeVisible();
    }
  });
});

test("T08 T09 pin B with one open request @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(85000);
  page.setDefaultTimeout(6000);
  await page.goto(server.url + studio);
  const w = page.locator(".fd"),
    go = async (name: string) => {
      const x = w.getByRole("button", { name, exact: true });
      await expect(x).toBeEnabled();
      await x.press("Enter");
    };
  const nums = async (label: string, x: number) => {
    const n = w.getByLabel(label, { exact: true });
    await n.fill(String(x));
    await n.press("Enter");
  };
  const source = signal(1, 144000);
  await w.getByLabel("Dùng WAV riêng").setInputFiles(source);
  await expect(w.getByText(/Chỉ có tín hiệu tổng/)).toBeVisible();
  const save = async (i: number) => {
    await w.getByLabel("Tên bản").fill("ABC"[i - 1]);
    await go("Lưu phiên bản");
    await expect(w.getByText("Đã lưu bản " + i, { exact: true })).toBeVisible();
  };
  await save(1);
  await go("Tình huống");
  for (const [i, text] of ["PRIVATE_LOCAL_ONLY", "Thử đuôi"].entries()) {
    await nums("Từ mốc", i + 1);
    await w.getByLabel("Điều nghe thấy").fill(text);
    await w.getByLabel("Muốn thay đổi gì").fill("Giảm tiếng");
    await go("Chốt nhận xét A");
    await expect(
      w.getByText(new RegExp("^" + (i + 1) + " nhận xét")),
    ).toBeVisible();
  }
  const dl = page.waitForEvent("download");
  await go("Xuất phiếu đang chọn");
  const note = JSON.parse(readFileSync((await (await dl).path())!, "utf8"));
  const read = async (n: unknown) =>
    w.getByLabel("Nhập phiếu góp ý").setInputFiles({
      name: "a.json",
      mimeType: "application/json",
      buffer: Buffer.from(JSON.stringify(n)),
    });
  await read(note);
  await expect(w.getByText("Đã có nhận xét này.")).toBeVisible();
  await read({ ...note, start: 9 });
  await expect(w.getByText(/Mốc ngoài vùng nghe/)).toBeVisible();
  await read({ ...note, revision: 4 });
  await expect(w.getByText(/Chưa có phiên bản/)).toBeVisible();
  await read({ ...note, wish: "<embed>" });
  await expect(w.getByText(/Cùng mã ·/)).toContainText("<embed>");
  await expect(w.locator("embed")).toHaveCount(0);
  await go("Kiểm bản giao");
  await nums("Mức tổng dB", -2);
  await go("Kết xuất và đo lại");
  await expect(w.getByText(/Đã đọc WAV/)).toBeVisible();
  await save(2);
  const wav = page.waitForEvent("download");
  await go("Xuất WAV");
  const pinned = readFileSync((await (await wav).path())!);
  await nums("Mức tổng dB", 1);
  await save(3);
  await go("Tình huống");
  await w.getByLabel("Bản sau để đối chiếu").selectOption("2");
  await w.getByRole("button", { name: /PRIVATE_LOCAL_ONLY/ }).click();
  await go("Cùng vị trí giây");
  await go("Lặp sau");
  await expect(w.getByText(/^Sau ·/)).toBeVisible();
  await page.keyboard.press("Escape");
  await nums("Đoạn đối chứng (s)", 2);
  await go("Đối chứng sau");
  await expect(w.getByText(/^Đối chứng sau ·/)).toBeVisible();
  await page.keyboard.press("Escape");
  await w.getByLabel("Quyết định cho bản sau").selectOption("Đã sửa");
  await w.getByLabel("Lý do xử lý").fill("Giảm mức tổng");
  await w.getByLabel(/Tôi đã nghe kiểm/).check();
  await w.getByLabel(/Người nghe đã xác nhận/).check();
  await page.screenshot({ path: info.outputPath("review.png") });
  await go("Tốt nghiệp");
  await w.getByLabel("Chốt bản giao").selectOption("3");
  await expect(w.getByText(/Chỉ giao nháp/)).toContainText("2 ý kiến");
  await w.getByLabel("Chốt bản giao").selectOption("2");
  await expect(w.getByText(/Chỉ giao nháp/)).toContainText("1 ý kiến");
  for (const k of [
    "Vai trò",
    "Yêu cầu",
    "Thay đổi sau phản hồi",
    "Bài học",
    "Ghi chú giao",
    "Nguồn âm và quyền",
    "Phạm vi chia sẻ",
  ])
    await w.getByLabel(k, { exact: true }).fill("Bản B dùng để thử");
  await w.getByLabel(/Tôi có quyền/).check();
  const download = page.waitForEvent("download");
  await go("Xuất hồ sơ và bản giao ZIP");
  const zip = readFileSync((await (await download).path())!);
  expect(zip.includes(pinned)).toBeTruthy();
  expect(zip.toString()).toContain('"unresolved": 1');
  expect(zip.toString()).not.toContain("PRIVATE_LOCAL_ONLY");
});

test("T10 T11 T12 T13 video pair and keyboard @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(160000);
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  await page.addInitScript(() => {
    const started = new Set<AudioBufferSourceNode>(),
      start = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function (...args) {
      started.add(this);
      this.addEventListener("ended", () => started.delete(this));
      start.apply(this, args);
    };
    // Closing an AudioContext can prevent delivery of a queued "ended".
    // A source is live until ended OR the engine reports its context closed.
    Object.defineProperty(window, "playingForTest", {
      get: () =>
        [...started].filter((s) => s.context.state !== "closed").length,
    });
    const stops = new Set<AudioBufferSourceNode>(),
      stop = AudioBufferSourceNode.prototype.stop;
    AudioBufferSourceNode.prototype.stop = function (...args) {
      stop.apply(this, args);
      stops.add(this);
    };
    Object.defineProperty(window, "stoppedAndClosed", {
      get: () => [...stops].filter((s) => s.context.state === "closed").length,
    });
  });
  await page.goto(server.url + studio);
  const w = page.locator(".fd"),
    v = w.locator(".video-brief");
  await page.setViewportSize({ width: 1440, height: 900 });
  await w.getByLabel("Dùng WAV riêng").setInputFiles(signal(1, 48000 * 32));
  await expect(w.getByText(/Chỉ có tín hiệu tổng/)).toBeVisible({
    timeout: 16000,
  });
  await w.getByText("Lưu phiên bản", { exact: true }).press("Enter");
  await expect(w.getByText("Đã lưu bản 1", { exact: true })).toBeVisible();
  await v.locator("summary").first().press("Enter");
  const go = async (name: string) => {
    const x = v.getByRole("button", { name, exact: true });
    await expect(x).toBeEnabled({ timeout: 15000 });
    await x.press("Enter");
  };
  const input = v.getByLabel("Nạp lại WAV video");
  const status = v.getByRole("status").filter({ hasText: /khung/ });
  const paths: string[] = [];
  for (const [i, n] of [30, 15].entries()) {
    if (i) await v.getByLabel("Vai trò đoạn").selectOption("Bản ngắn");
    await expect(v.getByText("Cắt, đo và lưu riêng")).toBeDisabled();
    await go("Nghe thử đuôi cắt");
    await expect(w.getByText(/^Xem trước điểm kết ·/)).toBeVisible();
    await page.keyboard.press("Escape");
    await go("Cắt, đo và lưu riêng");
    await expect(v.getByText(new RegExp("Đã lưu bản " + (i + 2)))).toBeVisible({
      timeout: 18000,
    });
    const dl = page.waitForEvent("download");
    await w.getByText("Xuất WAV", { exact: true }).press("Enter");
    const path = info.outputPath("source" + n + ".wav");
    await (await dl).saveAs(path);
    paths.push(path);
    expect(readFileSync(path).length).toBe(44 + n * 48000 * 6);
    if (!i) {
      await input.setInputFiles(signal(1, 44100 * 30, 1, 44100, 16));
      await expect(status).toContainText("48000 Hz");
      await expect(status).toContainText("24 bit");
      await expect(status).toContainText("hai kênh");
      for (const extra of [-2401, -2400, 2400, 2401]) {
        await input.setInputFiles(signal(1, 1440000 + extra));
        await expect(status).toContainText(1440000 + extra + " khung", {
          timeout: 12000,
        });
        if (Math.abs(extra) > 2400)
          await expect(status).toContainText("2401 khung kể cả");
        else await expect(status).not.toContainText("kể cả");
      }
    } else {
      await input.setInputFiles(paths[0]);
      await expect(status).toContainText("Không trùng");
    }
    await input.setInputFiles(path);
    await expect(status).toContainText(
      n * 48000 + " khung · 48000 Hz · Trùng bản",
      { timeout: 15000 },
    );
  }
  await v.getByLabel("Bản chính để giao").selectOption("2");
  await v.getByLabel("Bản ngắn để giao").selectOption("3");
  await v.getByLabel("Ghi chú giao bản chính").fill("Giữ câu đầu");
  await v.getByLabel("Ghi chú giao bản ngắn").fill("Kết sớm");
  await v.getByLabel("Tôi có quyền giao").check();
  for (const [width, height] of [
    [1440, 900],
    [1280, 720],
  ]) {
    await page.setViewportSize({ width, height });
    await v.getByLabel("Tôi có quyền giao").focus();
    await page.keyboard.press("Tab");
    const zip = v.getByText("Xuất ZIP video", { exact: true });
    await expect(zip).toBeFocused();
    await expect(zip).toBeInViewport();
    expect(
      await page.evaluate(
        () =>
          document.documentElement.scrollWidth <= innerWidth &&
          document.documentElement.scrollHeight <= innerHeight,
      ),
    ).toBe(true);
    await page.screenshot({ path: info.outputPath("video" + width + ".png") });
  }
  const down = page.waitForEvent("download", { timeout: 20000 });
  await page.keyboard.press("Enter");
  await (await down).saveAs(info.outputPath("pair.zip"));
  const folder = info.outputPath("clean");
  execFileSync(
    process.platform === "win32"
      ? ".venv/Scripts/python.exe"
      : ".venv/bin/python",
    [
      "-c",
      `import json,sys,zipfile
with zipfile.ZipFile(sys.argv[1]) as z:
    assert sorted(z.namelist()) == ["ghi-chu.json","main.wav","manifest.json","short.wav"]
    assert z.testzip() is None
    rows=json.loads(z.read("manifest.json"))["files"]
    assert [(f["name"],f["revision"],f["frames"]) for f in rows]==[("main.wav",2,1440000),("short.wav",3,720000)]
    z.extractall(sys.argv[2])`,
      info.outputPath("pair.zip"),
      folder,
    ],
    { cwd: process.env.DAW_TEST_ROOT || ".." },
  );
  const clean = await page.context().browser()!.newPage();
  try {
    await clean.goto(server.url + studio);
    for (const [i, file] of ["main.wav", "short.wav"].entries()) {
      const path = join(folder, file);
      expect(readFileSync(path).equals(readFileSync(paths[i]))).toBe(true);
      await clean.getByLabel("Dùng WAV riêng").setInputFiles(path);
      await expect(clean.locator(".prod>output").first()).toContainText(
        i ? "15.00 s" : "30.00 s",
      );
      await clean.getByText("Nghe cả bản", { exact: true }).click();
      await expect(clean.locator(".prod>output").first()).toContainText(
        /đỉnh mẫu trước/,
      );
      await clean.keyboard.press("Escape");
    }
  } finally {
    await clean.close();
  }
  await v.getByText(/Hồ sơ riêng · Video/).press("Enter");
  await v.getByLabel("Vai trò của tôi").fill("Biên tập");
  await w.getByText("Lưu phiên bản", { exact: true }).press("Enter");
  await expect(w.getByText("Đã lưu bản 4", { exact: true })).toBeVisible();
  await page.reload();
  await v.locator("summary").first().press("Enter");
  await v.getByText(/Hồ sơ riêng · Video/).press("Enter");
  await expect(v.getByLabel("Vai trò của tôi")).toHaveValue("Biên tập");
  await go("Nghe liền hai bản");
  const playing = () =>
    page.evaluate(() => Reflect.get(window, "playingForTest"));
  await expect.poll(playing).toBeGreaterThan(0);
  await page.keyboard.press("Escape");
  await expect.poll(playing).toBe(0);
  await go("Nghe liền hai bản");
  await expect.poll(playing).toBeGreaterThan(0);
  await w.getByText("Tự luyện", { exact: true }).first().click();
  await expect(page).toHaveURL(/practice/);
  await expect.poll(playing).toBe(0);
  await expect
    .poll(() => page.evaluate(() => Reflect.get(window, "stoppedAndClosed")))
    .toBeGreaterThanOrEqual(2);
  expect(errors).toEqual([]);
});

test("T05 light backup with measurements and no browser audio @pc", async ({
  page,
  server,
  browser,
}) => {
  test.setTimeout(65000);
  await page.goto(server.url + studio);
  await page.getByLabel("Dùng WAV riêng").setInputFiles(signal(1));
  await expect(page.getByText(/Chỉ có tín hiệu tổng/)).toBeVisible();
  const writing = page.waitForResponse((r) =>
    r.url().endsWith("production/save"),
  );
  await page.getByText("Lưu phiên bản", { exact: true }).click();
  const payload = JSON.parse((await (await writing).json())[0].payload);
  delete payload.projectId;
  delete payload.text.recheck;
  const opts = {
    cwd: process.env.DAW_TEST_ROOT || "..",
    input: Buffer.from(JSON.stringify(payload)),
  };
  const python =
    process.platform === "win32"
      ? ".venv/Scripts/python.exe"
      : ".venv/bin/python";
  // The optional archived source is used for a cross-release run on a full checkout.
  execFileSync(
    python,
    [
      "-c",
      `from pathlib import Path
import sys,json,uuid,os
if os.getenv("DAW_LEGACY_SOURCE"):
    sys.path.insert(0,os.environ["DAW_LEGACY_SOURCE"])
from api.classroom import migrate
from api.production import revisions,PageWrite
from api.foundation_journal import journal
from tests.test_production_learning import scale
from api.backups import backup
root=Path(sys.argv[1])
assert root.name.startswith("daw-react-")
p=root/"old.db"
migrate(p)
journal(p,scale(2),10)
revisions(p,PageWrite(profile="test",project="first",lane="pop",revision=0,operation=str(uuid.uuid4()),payload=sys.stdin.buffer.read().decode()))
(root/"old.zip").write_bytes(backup(p))`,
      server.libraryRoot,
    ],
    opts,
  );
  execFileSync(
    python,
    [
      "-c",
      `from pathlib import Path
import sys
from api.classroom import migrate
from api.backups import recover,backup
from api.production import revisions,PageKey,PageWrite
from api.foundation_journal import journal
from tests.test_foundation_journal import BOOK
from uuid import uuid4
root=Path(sys.argv[1])
assert root.name.startswith("daw-react-")
data=(root/"old.zip").read_bytes()
for _ in range(2):
    recovered=recover(root,data,recover(root,data,"").digest)
    p=root/f"recovered-{recovered.identifier}.sqlite3"
    migrate(p)
    migrate(p)
    rows=revisions(p,PageKey(profile="test",project="first",lane="pop"))
    assert len(rows)==1
    r=journal(p,BOOK)[3]
    assert r.formulas==1 and not r.independent
    data=backup(p)
revisions(root/"test.sqlite3",PageWrite(profile="test",project="first",lane="pop",revision=0,operation=str(uuid4()),payload=rows[0].payload))`,
      server.libraryRoot,
    ],
    opts,
  );
  const other = await browser.newPage();
  try {
    await other.goto(server.url + studio);
    await other.getByText(/^Sổ ·/).first().click();
    await other.getByLabel("Hồ sơ luyện").fill("test");
    await other.getByLabel("Tác phẩm", { exact: true }).fill("first");
    await other.getByText("Mở sổ này").click();
    await expect(other.getByText(/Sổ · test \/ first/)).toBeVisible();
    await other.getByText("Nghe cả bản", { exact: true }).click();
    await expect(other.getByText(/Chọn lại tệp nguồn/)).toBeVisible();
    await other.getByText("Nối lại WAV từ máy khác").click();
    await other.getByLabel("Chọn WAV để nối lại").setInputFiles(signal(1));
    await expect(other.getByText(/Đã nối lại/)).toBeVisible();
    await other.getByText("Nghe cả bản", { exact: true }).click();
    await expect(other.getByText(/đỉnh mẫu trước/)).toBeVisible();
  } finally {
    await other.close();
  }
});

test("T08 T10 hands-on voice space and manual mapping to the short cut @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(80000);
  await page.goto(server.url + studio);
  const w = page.locator(".fd"),
    v = w.locator(".video-brief");
  const go = async (name: string) => {
    const button = w.getByRole("button", { name, exact: true });
    await expect(button).toBeEnabled({ timeout: 10000 });
    await button.press("Enter");
  };
  const edit = async (label: string, n: number) => {
    const x = w.getByLabel(label, { exact: true });
    await x.fill(String(n));
    await x.press("Enter");
  };
  const cut = async (i: number) => {
    await go("Nghe thử đuôi cắt");
    await go("Cắt, đo và lưu riêng");
    await expect(v.getByText(new RegExp("Đã lưu bản " + i))).toBeVisible({
      timeout: 13000,
    });
  };
  await w.getByLabel("Dùng WAV riêng").setInputFiles(signal(1, 48000 * 31));
  await expect(w.getByText(/Chỉ có tín hiệu tổng/)).toBeVisible();
  await go("Lưu phiên bản");
  await expect(w.getByText("Đã lưu bản 1", { exact: true })).toBeVisible();
  await v.locator("summary").first().click();
  await cut(2);
  await go("Ghi góp ý tại mốc");
  await w.getByLabel("Bản nghe gốc").selectOption("2");
  await w.getByLabel("Người nhận xét").selectOption("Mô phỏng");
  await edit("Từ mốc", 22);
  await w.getByLabel("Điều nghe thấy").fill("Nền dày khi vào lời");
  await w.getByLabel("Muốn thay đổi gì").fill("Chừa khoảng và giữ đuôi");
  await go("Chốt nhận xét A");
  await expect(w.getByText(/1 nhận xét ·/)).toBeVisible();
  await go("Yêu cầu");
  await v.locator("summary").first().click();
  await edit("Lời vào sau (s)", 22);
  await edit("Nền dưới lời (dB)", -3);
  await cut(3);
  await go("Nghe vùng lời sau cắt");
  await expect(w.getByText(/Vùng lời đọc · 3/)).toBeVisible();
  await page.keyboard.press("Escape");
  await v.getByLabel("Vai trò đoạn").selectOption("Bản ngắn");
  await cut(4);
  await go("Ghi góp ý tại mốc");
  await expect(w.getByText(/Bản 2 → Bản 4 · Chưa đối chiếu/)).toBeVisible();
  await expect(w.getByText("Cùng vị trí giây", { exact: true })).toBeDisabled();
  await edit("Căn mốc sau (s)", 6);
  await go("Lặp sau");
  await expect(w.getByText(/^Sau ·/)).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(w.getByText(/Bản 2 · 22–22/)).toBeVisible();
  await w.getByLabel("Bản sau để đối chiếu").selectOption("3");
  await go("Cùng vị trí giây");
  await edit("Đoạn đối chứng (s)", 28);
  await go("Đối chứng sau");
  await expect(w.getByText(/^Đối chứng sau ·/)).toBeVisible();
  await page.screenshot({ path: info.outputPath("voice.png") });
});

test("T08 T11 T12 T14 DAW job keeps B and open stem @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(120000);
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto(server.url + studio);
  const w = page.locator(".fd"),
    v = w.locator(".video-brief");
  await w.getByLabel("Dùng WAV riêng").setInputFiles(signal(1, 48000 * 32));
  await expect(w.getByText(/Chỉ có tín hiệu tổng/)).toBeVisible({
    timeout: 15000,
  });
  await w.getByText("Lưu phiên bản", { exact: true }).click();
  await w.getByText("Đã lưu bản 1", { exact: true }).waitFor();
  await v.locator("summary").first().press("Enter");
  const files: Buffer[] = [];
  for (let i = 0; i < 2; i++) {
    if (i) await v.getByLabel("Vai trò đoạn").selectOption("Bản ngắn");
    await v.getByText("Nghe thử đuôi cắt", { exact: true }).click();
    await w.getByText(/^Xem trước điểm kết ·/).waitFor();
    await page.keyboard.press("Escape");
    await v.getByText("Cắt, đo và lưu riêng", { exact: true }).click();
    await v.getByText(new RegExp("Đã lưu bản " + (i + 2))).waitFor();
    const dl = page.waitForEvent("download");
    await w.getByText("Xuất WAV", { exact: true }).click();
    files.push(readFileSync((await (await dl).path())!));
  }
  await w.getByText("Thực hành trong FL Studio", { exact: true }).click();
  await w.getByText(/Nhận việc độc lập/).click();
  const box = (name: string) => w.getByRole("combobox", { name, exact: true });
  await box("Bản đầu").selectOption("mix-1");
  for (const id of [2, 3, 2])
    await box("Bản chính 30 s").selectOption("mix-" + id);
  await box("Bản rút 15 s").selectOption("mix-3");
  for (const name of [
    "Phạm vi ban đầu",
    "Sản phẩm giao",
    "Hạn dự kiến",
    "Số lượt sửa",
    "Câu hỏi cho khách",
    "Phần trong phạm vi và phần cần xác nhận thêm",
    "Phút thực tế tự khai",
    "Lý do chọn bản",
  ])
    await w.getByLabel(name, { exact: true }).fill("private-check");
  await w.getByLabel("Ghi chú gửi khách").fill("Chưa giao bản bỏ dẫn");
  await w.getByText("Xin giúp · Sửa bài").click();
  await w.getByLabel(/Cần xin project/).check();
  await w.getByLabel(/Có quyền và xác nhận/).check();
  await w.getByText("Nghe Bản chính 30 s").click();
  await w.getByText(/Bản chính 30 s · 2/).waitFor();
  const down = page.waitForEvent("download", { timeout: 25000 });
  await w.getByText("Kiểm và đóng gói nhận việc").press("Enter");
  const file = info.outputPath("job.zip"),
    dir = info.outputPath("unpacked");
  await (await down).saveAs(file);
  execFileSync(
    process.platform === "win32"
      ? ".venv/Scripts/python.exe"
      : ".venv/bin/python",
    [
      "-c",
      `import zipfile,json,sys,wave
with zipfile.ZipFile(sys.argv[1]) as z:
 assert sorted(z.namelist())==['ghi-chu.json','main.wav','manifest.json','short.wav']
 assert all(b'private-check' not in z.read(x) for x in z.namelist())
 m=json.loads(z.read('manifest.json'))
 assert m['draft'] and m['unresolved']==1 and [x['revision'] for x in m['files']]==[2,3]
 z.extractall(sys.argv[2])
 for f,n in [('main.wav',30),('short.wav',15)]:
  with wave.open(sys.argv[2]+'/'+f) as w:
   assert (w.getnframes(),w.getnchannels(),w.getsampwidth())==(48000*n,2,3)`,
      file,
      dir,
    ],
    { cwd: ".." },
  );
  expect(readFileSync(dir + "/main.wav").equals(files[0])).toBe(true);
  expect(readFileSync(dir + "/short.wav").equals(files[1])).toBe(true);
  await w.getByText(/Mở hồ sơ riêng · bản 2/).click();
  await expect(w.getByText(/Hồ sơ riêng · Bản 2/)).toBeVisible();
  await page.goto(server.url + "/progress");
  await page.getByText(/Sổ thực hành DAW/).press("Enter");
  await page.getByText(/Bàn giao · 1 lượt/).press("Enter");
  await expect(page.getByText(/Sửa bài có hỗ trợ/)).toBeVisible();
  await page.screenshot({ path: info.outputPath("ledger.png") });
  await page.getByRole("dialog").getByRole("link").click();
  await expect(box("Bản chính 30 s")).toHaveValue("mix-2");
  expect(errors).toEqual([]);
});
