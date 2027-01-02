import { test } from "./server";
import { expect, type Page } from "@playwright/test";
import { execFileSync } from "node:child_process";

const py =
  process.platform === "win32"
    ? ".venv/Scripts/python.exe"
    : ".venv/bin/python";

async function begin(page: Page, base: string) {
  await page.goto(base + "/learn/foundation/piece");
  const w = page.locator(".fd");
  await w.getByLabel("Kick 1", { exact: true }).click();
  await w.getByLabel("Bass 1", { exact: true }).selectOption("1");
  await w.getByLabel("Giai điệu 1", { exact: true }).selectOption("3");
  await w.getByLabel("Hợp âm · bậc").selectOption("1");
  await w.getByText("Nhân 4 → 8 ô").click();
  await w.getByText("Nhân 8 → 16 ô").click();
  await w.getByRole("button", { name: "Lưu nháp", exact: true }).click();
  await w
    .getByText("Thực hành trong FL Studio", { exact: true })
    .press("Enter");
  await expect(
    w.getByRole("combobox", { name: "Bản nguồn", exact: true }),
  ).toHaveValue("piece-1");
  return w;
}
async function send(page: Page) {
  const w = page.locator(".fd");
  await w.getByLabel(/Được phép mang WAV/).check();
  const pending = page.waitForEvent("download", { timeout: 12000 });
  await w.getByText("Xuất gói thực hành", { exact: true }).press("Enter");
  const download = await pending;
  await download.saveAs(test.info().outputPath("practice.zip"));
  return download.path();
}
test("T01 T02 T05 export independent file @pc", async ({
  page,
  server,
}, info) => {
  const bad: string[] = [];
  page.on("pageerror", (e) => bad.push(e.message));
  await page.route("**/*", (r) => {
    const u = new URL(r.request().url());
    if (u.origin !== server.url || /gemini|ollama|coach\//.test(u.pathname)) {
      bad.push(u.pathname);
      return r.abort();
    }
    return r.continue();
  });
  const w = await begin(page, server.url);
  await w.getByText("Nghe đoạn sửa", { exact: true }).press("Enter");
  await page.keyboard.press("Escape");
  for (const [width, height] of [
    [1280, 720],
    [1440, 900],
  ]) {
    await page.setViewportSize({ width, height });
    await page.screenshot({ path: info.outputPath("daw" + width + ".png") });
    expect(
      await page.evaluate(
        () =>
          document.documentElement.scrollWidth <= innerWidth &&
          document.documentElement.scrollHeight <= innerHeight,
      ),
    ).toBe(true);
  }
  const path = await send(page);
  execFileSync(
    py,
    [
      "-c",
      `import sys,io,json,zipfile,wave,mido,hashlib
with zipfile.ZipFile(sys.argv[1]) as z:
 m=json.loads(z.read("manifest.json"))
 assert m['last']-m['first']==3
 for f in m['assets']:
    assert hashlib.sha256(z.read(f['name'])).hexdigest()==f['digest']
 mid=mido.MidiFile(file=io.BytesIO(z.read("practice.mid")))
 assert mid.type==1 and mid.ticks_per_beat==480 and len(mid.tracks)==2 and mid.tracks[1].name=="Bass"
 assert sum(x.time for x in mid.tracks[1])==7680
 assert wave.open(io.BytesIO(z.read("reference.wav"))).getnframes()==460800`,
      path!,
    ],
    { cwd: process.env.DAW_TEST_ROOT || ".." },
  );
  await expect(w.getByText(/Đã kiểm và lưu/)).toBeVisible();
  expect(bad).toEqual([]);
});

test("T06 T07 T10 T14 file identity and return @pc", async ({
  page,
  server,
}, info) => {
  const w = await begin(page, server.url);
  await send(page);
  const input = w.getByLabel("MIDI trả về");
  const upload = (hex: string) =>
    input.setInputFiles({
      name: "b.mid",
      mimeType: "audio/midi",
      buffer: Buffer.from(hex, "hex"),
    });
  await upload("00");
  await expect(w.getByText(/Không đọc được MIDI/)).toBeVisible();
  const file =
    "4d546864000000060000000101e04d54726b0000000f826891286483709128008820ff2f00";
  await upload(file);
  await expect(w.getByText(/thay đổi nốt/)).toBeVisible();
  await w.getByLabel("Mốc giây").fill("22");
  await w.getByLabel("Mốc giây").press("Enter");
  await expect(w.getByText(/Ngoài thời lượng/)).toBeVisible();
  await w.getByLabel("Mốc giây").fill("0");
  await w.getByLabel("Mốc giây").press("Enter");
  await w
    .getByRole("combobox", { name: "Cách hiểu" })
    .selectOption("Tôi muốn thử lại");
  await w.getByRole("button", { name: /Nghe B ·/ }).press("Enter");
  await w.getByText("Lưu bản trả về", { exact: true }).click();
  await w.getByText("Nhập bản khác từ lần xuất này").click();
  await upload(file);
  await expect(w.getByText(/Trùng nội dung/)).toBeVisible();
  await upload(file.replace("2864", "2871"));
  await expect(w.getByRole("button", { name: "Lưu bản trả về" })).toBeVisible();
  await w
    .getByRole("combobox", { name: "Cách hiểu" })
    .selectOption("Chưa xác định");
  await w.getByText("Lưu bản trả về", { exact: true }).click();
  await w.getByText("Nhập bản khác từ lần xuất này").waitFor();
  await page.reload();
  await expect(w.getByRole("combobox", { name: "Cách hiểu" })).toHaveValue(
    "Chưa xác định",
  );
  await w.getByRole("button", { name: /Nghe A ·/ }).scrollIntoViewIfNeeded();
  await page.screenshot({ path: info.outputPath("return.png") });
  const count = () => page.evaluate(() => Reflect.get(window, "activeVoices"));
  await page.evaluate(() => {
    const voices = new Set<AudioBufferSourceNode>();
    const start = AudioBufferSourceNode.prototype.start,
      stop = AudioBufferSourceNode.prototype.stop;
    AudioBufferSourceNode.prototype.start = function (...args) {
      voices.add(this);
      start.apply(this, args);
    };
    AudioBufferSourceNode.prototype.stop = function (...args) {
      voices.delete(this);
      stop.apply(this, args);
    };
    Object.defineProperty(window, "activeVoices", { get: () => voices.size });
  });
  expect(await count()).toBe(0);
  await w.getByRole("button", { name: /Nghe A ·/ }).press("Enter");
  await expect.poll(count).toBe(1);
  await w.getByText("Quay lại bài", { exact: true }).press("Enter");
  await expect(w.getByText("Nhập bản khác từ lần xuất này")).toHaveCount(0);
  await expect.poll(count).toBe(0);
});

test("T01 six lessons offline resume @pc", async ({ page, server }, info) => {
  const bad: string[] = [];
  await page.route("**/*", (r) => {
    const u = new URL(r.request().url());
    if (u.origin !== server.url || /gemini|ollama|coach\//.test(u.pathname)) {
      bad.push(u.pathname);
      return r.abort();
    }
    return r.continue();
  });
  const w = await begin(page, server.url);
  await w.getByText(/Làm trên web ·/).press("Enter");
  await w.getByLabel("Dự đoán trước khi nghe").fill("Bass ở đầu");
  await w.getByText("Nghe ví dụ gốc").click();
  await w
    .getByRole("combobox", { name: "Quyết định trên web" })
    .selectOption("Giữ gốc");
  await w
    .getByLabel("Mốc đầu, cuối và cách kiểm")
    .fill("Có nốt đầu vùng, cuối nghỉ");
  await w.getByText("Lưu bài trên web").click();
  await expect(
    w.getByRole("combobox", { name: "Lịch sử thực hành" }),
  ).not.toHaveValue("");
  for (let i = 2; i <= 6; i++) {
    await w
      .getByRole("combobox", { name: "Chọn buổi" })
      .selectOption(String(i));
    await w.getByText(/Làm trên web ·/).click();
    await expect(w.getByText("Nghe ví dụ gốc")).toBeVisible();
  }
  await send(page);
  await page.goto(server.url + "/today");
  await page.getByText(/Tiếp lần xuất 6/).click();
  await expect(w.getByLabel("WAV trả về")).toBeVisible();
  await page.screenshot({ path: info.outputPath("lesson.png") });
  expect(bad).toEqual([]);
});

test("T08 T09 stems, hidden control, device @pc", async ({
  page,
  server,
}, info) => {
  const w = await begin(page, server.url);
  const reveal = async () => {
    await w.getByText(/Nghe ẩn tên ·/).press("Enter");
  };
  await reveal();
  await w.getByText("Bản A", { exact: true }).click();
  await w.getByText("Thiết bị có vấn đề").click();
  await expect(w.getByText(/Đã tạm dừng, không chấm/)).toBeVisible();
  await expect(w.getByText("Đối chiếu đáp án")).toBeDisabled();
  await page.reload();
  await reveal();
  await expect(w.getByText(/Đuôi nào còn/)).toBeVisible();
  for (const index of [0, 1]) {
    await w.getByText("Bản A", { exact: true }).click();
    await w.getByText("Bản B", { exact: true }).click();
    await w
      .getByRole("combobox", { name: "Chọn bản", exact: true })
      .selectOption("Không nghe thấy khác biệt");
    await expect(
      w
        .getByText(/Hai bản giống nhau\./, { exact: false })
        .filter({ hasNotText: /Có thể/ }),
    ).toHaveCount(0);
    await w.getByText("Đối chiếu đáp án").click();
    await w.getByText("Lượt nghe khác").waitFor();
    if (index === 0) {
      await w.getByText("Lượt nghe khác").click();
      await page.reload();
      await expect(w.getByText(/Lớp nào nhô lên/)).toBeVisible();
    }
  }
  await expect(w.getByText(/Khớp đáp án kỹ thuật/)).toBeVisible();
  await w.getByText(/ghép stem/).click();
  for (const [i, name] of ["Trống", "Bass"].entries()) {
    const wave = execFileSync(
      py,
      [
        "-c",
        `import io,wave,sys
b=io.BytesIO()
with wave.open(b,'wb') as f:
 f.setparams((1,2,24000,0,'NONE',''))
 f.writeframes(bytes(2400*${i})+b'\\x34\\x00\\x21\\xff'*12000)
sys.stdout.buffer.write(b.getvalue())`,
      ],
      { cwd: ".." },
    );
    await w.getByLabel(name + " · Thiếu stem").setInputFiles({
      name: "track.wav",
      mimeType: "audio/wav",
      buffer: wave,
    });
    await w.getByText("Solo " + name, { exact: true }).waitFor();
  }
  await expect(w.getByText(/Thông số khác nhau/)).toBeVisible();
  await w.getByLabel("Trễ Trống (s)").fill("0.05");
  await w.getByLabel(/Đã kiểm cùng bản/).check();
  await w.getByText("Nghe ghép", { exact: true }).click();
  await w.getByText("Hoàn tác", { exact: true }).click();
  await expect(w.getByLabel("Trễ Trống (s)")).toHaveValue("0");
  await page.screenshot({ path: info.outputPath("stems.png") });
});

test("T07 T08 T10 WAV and evidence stay in one book @pc", async ({
  page,
  server,
}, info) => {
  const w = await begin(page, server.url);
  const path = await send(page);
  const sample = execFileSync(
    py,
    [
      "-c",
      `import sys,zipfile
with zipfile.ZipFile(sys.argv[1]) as z:sys.stdout.buffer.write(z.read('reference.wav'))`,
      path!,
    ],
    { cwd: "..", maxBuffer: 6000000 },
  );
  await w
    .getByLabel("WAV trả về", { exact: true })
    .setInputFiles({ buffer: sample, name: "bass.wav", mimeType: "audio/wav" });
  await w.getByLabel("Mốc giây").fill("2");
  await w.getByLabel("Mốc giây").press("Enter");
  await w.getByLabel("B lệch (s)").fill("0.1");
  await w.getByLabel("B lệch (s)").press("Enter");
  await w.getByRole("button", { name: "Nghe B · 2.100 s" }).click();
  await w
    .getByRole("combobox", { name: "Cách hiểu" })
    .selectOption("Chưa xác định");
  await w.getByText("Lưu bản trả về", { exact: true }).click();
  await w.getByText("Nhập bản khác từ lần xuất này").waitFor();
  await page.reload();
  await expect(
    w.getByRole("button", { name: "Nghe B · 2.100 s" }),
  ).toBeVisible();
  await w.getByText("Quay lại bài", { exact: true }).click();
  await page.getByText(/^Sổ ·/).first().click();
  await page.getByLabel("Tác phẩm", { exact: true }).fill("Khác");
  await page.getByText("Mở sổ này").click();
  await expect(page.getByText(/^Sổ · .*Khác/)).toBeVisible();
  await w.getByText("Thực hành trong FL Studio", { exact: true }).click();
  await expect(w.getByText(/Lưu bản đầu tại/)).toBeVisible();
  await expect(
    w.getByRole("combobox", { name: "Lịch sử thực hành" }).locator("option"),
  ).toHaveCount(1);
  await page.screenshot({ path: info.outputPath("blank.png") });
});

test("T05 T15 prepare 96 BPM region for manual FL check @pc", async ({
  page,
  server,
}, info) => {
  await page.goto(server.url + "/learn/foundation/piece");
  const w = page.locator(".fd");
  await w
    .getByRole("combobox", { name: "BPM", exact: true })
    .selectOption("96");
  for (const i of [3, 4, 7, 8, 9, 10]) {
    await w.getByRole("button", { name: "Ô " + i, exact: true }).click();
    await w.getByLabel("Kick 1", { exact: true }).click();
    await w
      .getByLabel(i === 8 ? "Bass 4" : "Bass 1", { exact: true })
      .selectOption("1");
  }
  await w.getByRole("button", { name: "Ô 7", exact: true }).click();
  await w.getByRole("button", { name: "Lưu nháp", exact: true }).click();
  await w
    .getByText("Thực hành trong FL Studio", { exact: true })
    .press("Enter");
  await expect(w.getByText(/96 BPM cố định · ô 7 ở 15.000 s/)).toBeVisible();
  const path = await send(page);
  execFileSync(
    py,
    [
      "-c",
      `import sys,json,io,wave,mido,zipfile
with zipfile.ZipFile(sys.argv[1]) as z:
 m=json.loads(z.read('manifest.json'))
 assert (m['first'],m['last'],m['sourceBeat'],m['localFirst'])==(7,10,24,1)
 midi=mido.MidiFile(file=io.BytesIO(z.read("practice.mid")))
 ticks=0
 hits=[]
 for x in midi.tracks[1]:
    ticks+=x.time
    if x.type=="note_on" and x.velocity:hits.append(ticks)
 assert hits==[0,3360,3840,5760],hits
 assert midi.length==10
 for name,frames in [('reference.wav',480000),('control.wav',240000)]:
    with wave.open(io.BytesIO(z.read(name))) as w:
        assert w.getnframes()==frames and w.getframerate()==48000`,
      path!,
    ],
    { cwd: ".." },
  );
  await page.screenshot({ path: info.outputPath("handoff.png") });
});

test("T08 external stereo exports audio only @pc", async ({ page, server }) => {
  await page.goto(server.url + "/learn/foundation/production");
  const w = page.locator(".fd");
  const buffer = execFileSync(
    py,
    [
      "-c",
      `import sys,io,wave
b=io.BytesIO()
with wave.open(b,'wb') as f:
 f.setparams((2,2,24000,0,'NONE',''))
 f.writeframes(b'\\x20\\x00\\x30\\x00\\xe0\\xff\\xd0\\xff'*180000)
sys.stdout.buffer.write(b.getvalue())`,
    ],
    { cwd: "..", maxBuffer: 2000000 },
  );
  await w
    .getByLabel("Dùng WAV riêng")
    .setInputFiles({ name: "master.wav", mimeType: "audio/wav", buffer });
  await w.getByText(/Chỉ có tín hiệu tổng/).waitFor();
  await w.getByText("Lưu phiên bản", { exact: true }).click();
  await w.getByText("Đã lưu bản 1", { exact: true }).waitFor();
  await w.getByText("Thực hành trong FL Studio", { exact: true }).click();
  await w.getByText(/Chỉ có audio tổng/).waitFor();
  const path = await send(page);
  execFileSync(
    py,
    [
      "-c",
      `import sys,zipfile
with zipfile.ZipFile(sys.argv[1]) as z:
 assert sorted(z.namelist())==['control.wav','manifest.json','phieu.html','reference.wav']
 import io,wave
 with wave.open(io.BytesIO(z.read("reference.wav"))) as f:
  assert (f.getframerate(),f.getnchannels(),f.getnframes())==(24000,2,240000)`,
      path!,
    ],
    { cwd: ".." },
  );
  await expect(w.getByLabel("MIDI trả về")).toHaveCount(0);
});

test("T07 T12 relink exact A and B in a clean browser without resubmitting @pc", async ({
  page,
  browser,
  server,
}, info) => {
  const w = await begin(page, server.url);
  const path = await send(page);
  const b = Buffer.from(
    "4d546864000000060000000101e04d54726b0000000f826891286483709128008820ff2f00",
    "hex",
  );
  const input = { name: "same.mid", mimeType: "audio/midi", buffer: b };
  await w.getByLabel("MIDI trả về").setInputFiles(input);
  await w
    .getByRole("combobox", { name: "Cách hiểu" })
    .selectOption("Tôi muốn thử lại");
  await w.getByText("Lưu bản trả về", { exact: true }).click();
  await w.getByText("Nhập bản khác từ lần xuất này").waitFor();
  const other = await browser.newPage({
    viewport: { width: 1440, height: 900 },
  });
  try {
    await other.goto(page.url());
    const pick = other.getByLabel("Nối lại tệp của lần này");
    await expect(pick).toBeVisible();
    await expect(other.getByText(/Thiếu MIDI A/)).toBeVisible();
    await pick.setInputFiles({ ...input, buffer: Buffer.from("wrong") });
    await expect(other.getByText(/Tệp không thuộc lần này/)).toBeVisible();
    const unpack = (name: string) =>
      execFileSync(
        py,
        [
          "-c",
          "import zipfile,sys;sys.stdout.buffer.write(zipfile.ZipFile(sys.argv[1]).read(sys.argv[2]))",
          path!,
          name,
        ],
        { cwd: "..", maxBuffer: 6000000 },
      );
    await pick.setInputFiles([
      input,
      { ...input, buffer: unpack("practice.mid") },
    ]);
    await expect(other.getByText(/thay đổi nốt/)).toBeVisible();
    await expect(other.getByText(/Thiếu WAV A/)).toBeVisible();
    await pick.scrollIntoViewIfNeeded();
    await other.screenshot({ path: info.outputPath("relink.png") });
    await pick.setInputFiles(
      ["reference.wav", "control.wav"].map((name) => ({
        name,
        mimeType: "audio/wav",
        buffer: unpack(name),
      })),
    );
    await expect(
      other.getByText("Đã nối đủ tệp, giữ nguyên lịch sử."),
    ).toBeVisible();
    await other.reload();
    await expect(
      other.getByRole("combobox", { name: "Cách hiểu" }),
    ).toHaveValue("Tôi muốn thử lại");
    await expect(
      other
        .getByRole("combobox", { name: "Lịch sử thực hành" })
        .locator("option"),
    ).toHaveCount(3);
    await expect(other.getByText(/Thiếu MIDI A/)).toHaveCount(0);
    await other.getByRole("button", { name: /Nghe B ·/ }).press("Enter");
  } finally {
    await other.close();
  }
});
