import { test } from "./server";
import { expect } from "@playwright/test";

test("T08 circle and six paths save choices @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(110000);
  page.setDefaultTimeout(12000);
  await page.goto(server.url + "/today");
  await page.getByText("Nhạc lý từ đầu · 6 chặng").press("Enter");
  const w = page.locator(".fd-stage");
  for (const i of [0, 1, 3, 4, 5, 2]) {
    await w
      .locator("section > .fd-row")
      .first()
      .getByRole("button")
      .nth(i)
      .press("Enter");
    await w.getByText("Học sâu hơn", { exact: true }).press("Enter");
    await w.getByText("Nghe nháp A").press("Enter");
    if (i === 2) {
      await w.getByText("Tắt gợi ý · đề mới").press("Enter");
      await expect(w.getByLabel("Điểm đầu")).toHaveValue("1");
      await expect(w.locator("p[role=status]")).toHaveCount(0);
      await w.getByText("Dựng giọng đến bằng tám phím").press("Enter");
      for (const n of [62, 64, 66, 67, 69, 71, 73, 74])
        await w.getByLabel(new RegExp("MIDI " + n + "$")).press("Enter");
      const fields = w.locator(".fd-answers select");
      for (const [n, v] of [4, 4, 4, 4, 3, 1].entries()) {
        await fields.nth(n).press("Home");
        for (let m = 0; m <= v; m++) await fields.nth(n).press("ArrowDown");
      }
      await w.getByText("Đối chiếu lựa chọn").press("Enter");
      await expect(w.locator("p[data-passed=true]")).toContainText("Giọng đến");
      await expect(w.locator("p[data-passed=true]")).toContainText(
        "Tám phím · đúng",
      );
      await page.screenshot({ path: info.outputPath("circle.png") });
    }
    await w.getByLabel("Lý do nghe được").fill("So tiếng cuối " + i);
    await w.getByText("Lưu hai nháp và quyết định").press("Enter");
    await expect(w.getByText(/Đã lưu 1 lượt/)).toBeVisible();
    await page.reload();
    await expect(w.getByLabel("Lý do nghe được")).toHaveValue(
      "So tiếng cuối " + i,
    );
  }
  await w.getByText("Thử hai cách kết trong Sản xuất").press("Enter");
  await page.getByText("Đặt kết A và B từ ô 1").press("Enter");
  for (const k of ["1", "2"]) {
    await page.keyboard.press(k);
    await expect(page.locator(".prod output[aria-live]")).toContainText(
      (k === "1" ? "A" : "B") + " · ",
    );
    await page.keyboard.press("Escape");
  }
});

test("T07 T09 T10 offline source to mix on one notebook @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(120000);
  page.setDefaultTimeout(13000);
  const denied: string[] = [],
    errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.route("**/*", (r) => {
    const u = new URL(r.request().url());
    if (u.origin !== server.url || /gemini|ollama|embedding/.test(u.pathname)) {
      denied.push(u.pathname);
      return r.abort();
    }
    return r.continue();
  });
  await page.goto(server.url + "/learn/foundation/piece");
  const w = page.locator(".fd");
  const button = (name: string) => w.getByRole("button", { name, exact: true });
  await w.getByLabel("Kick 1", { exact: true }).click();
  await w.getByLabel("Bass 1", { exact: true }).selectOption("1");
  await w.getByLabel("Giai điệu 1", { exact: true }).selectOption("3");
  await w.getByLabel("Hợp âm · bậc").selectOption("1");
  await w.getByText("Nhân 4 → 8 ô").click();
  await w.getByText("Nhân 8 → 16 ô").click();
  await button("Lưu nháp").click();
  await w.getByText("Dùng bản đã lưu để sản xuất").press("Enter");
  await w.getByLabel("Từ bản 16 ô").selectOption("1");
  await w.getByLabel("Người nghe và mục tiêu").fill("Đệm mở thoáng cho giọng");
  await page.screenshot({ path: info.outputPath("brief.png") });
  await button("Nhịp").click();
  await w
    .getByRole("combobox", { name: "Hi-hat", exact: true })
    .selectOption({ label: "8 bước" });
  await button("Giữ A").click();
  await w.getByLabel("Swing %").fill("24");
  await w.getByLabel("Swing %").press("Enter");
  await button("2 · Nghe B").click();
  await expect(w.getByText(/đỉnh mẫu trước/)).toBeVisible();
  await page.keyboard.press("Escape");
  await page.screenshot({ path: info.outputPath("groove.png") });
  await button("Bass").click();
  await w.getByLabel(/Độ dài · xung/).fill("660");
  await w.getByLabel(/Độ dài · xung/).press("Enter");
  await button("Viết câu").click();
  await w.getByText("Nhắc hai ô tiếp").click();
  await button("Âm sắc").click();
  await w.getByLabel("Dạng sóng").selectOption({ label: "Sin" });
  await button("Bố cục").click();
  await expect(w.getByText(/Đủ độ dài demo/)).toBeVisible();
  await button("Lưu phiên bản").click();
  await expect(w.getByText("Đã lưu bản 1", { exact: true })).toBeVisible();
  const shapes = w.locator(".prod-map").getByRole("combobox");
  await shapes.nth(1).selectOption({ label: "Thêm hat" });
  await button("Giữ A").click();
  await shapes.nth(1).selectOption({ label: "Đủ" });
  await shapes.nth(0).selectOption({ label: "Đủ" });
  await button("Hoàn tác").click();
  await expect(shapes.nth(0)).toHaveValue("Bớt lớp");
  await button("Thêm đoạn").click();
  await button("Mix").click();
  await w.getByLabel("Dự đoán trước khi sửa").fill("Thử thu đuôi để nghe nhịp");
  await button("Vang lấn đuôi").click();
  await w.getByLabel("Quyết định A/B và lý do").fill("Giữ điểm vào");
  await button("Lưu phiên bản").click();
  await expect(w.getByText("Đã lưu bản 2", { exact: true })).toBeVisible();
  await page.reload();
  await expect(w.getByLabel("Quyết định A/B và lý do")).toHaveValue(
    "Giữ điểm vào",
  );
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.screenshot({ path: info.outputPath("mix.png") });
  await w.getByText(/Về bản 16 ô 1/).press("Enter");
  await w.getByText("Lưới", { exact: true }).click();
  await expect(w.getByLabel("Kick 1", { exact: true })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  expect(errors).toEqual([]);
  expect(denied).toEqual([]);
});

import { pcmWave } from "../src/pcm10";
import { readFileSync } from "node:fs";

test("T11 T13 WAV and stems have separate evidence across briefs @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(130000);
  page.setDefaultTimeout(16000);
  await page.goto(server.url + "/learn/foundation/production");
  const w = page.locator(".fd");
  const project = w.getByLabel("Dự án sản xuất");
  const a = Float32Array.from(
    { length: 44100 * 3 },
    (_, i) => 0.1 * Math.sin((2 * Math.PI * i) / 100),
  );
  const b = Float32Array.from(a, (_, i) =>
    i < 500 ? 0 : 0.2 * Math.sin((2 * Math.PI * i) / 200),
  );
  const file = (name: string, data: Float32Array[]) => ({
    name,
    mimeType: "audio/wav",
    buffer: Buffer.from(pcmWave(data, 44100, 24)),
  });
  await w.getByLabel("Dùng WAV riêng").setInputFiles(file("track.wav", [a, b]));
  await expect(w.getByText(/Chỉ có tín hiệu tổng/)).toBeVisible();
  await expect(w.getByLabel("Nghe lớp")).toHaveCount(0);
  await w.getByText("Kiểm bản giao", { exact: true }).click();
  await w.getByLabel(/Giao cả stem/).check();
  await w.getByLabel("drums.wav").check();
  await w.getByLabel("bass.wav").check();
  await w.getByText("Kết xuất và đo lại").click();
  await expect(w.getByText(/Đã đọc WAV/)).toContainText("2 kênh");
  const stems = w.getByLabel("Nhập các stem");
  await stems.setInputFiles(file("bass.wav", [b.slice(500)]));
  await expect(w.getByText(/kiểm tần số/)).toBeVisible();
  await stems.setInputFiles([file("drums.wav", [a]), file("bass.wav", [b])]);
  await w.getByText(/Nghe bass.wav/).click();
  await expect(w.getByText(/đỉnh mẫu trước/)).toBeVisible();
  await page.keyboard.press("Escape");
  await w.getByLabel(/cùng gốc thời gian/).check();
  await expect(w.getByText(/Đủ kiểm tra định dạng/)).toBeVisible();
  await page.screenshot({ path: info.outputPath("stems.png") });
  for (const lane of ["pop", "rap", "house", "final"]) {
    if (lane !== "pop") await project.selectOption(lane);
    await expect(project).toHaveValue(lane);
    await w.getByText("Tình huống", { exact: true }).click();
    await w
      .getByLabel("Phạm vi và thông tin còn thiếu")
      .fill("Phạm vi " + lane);
    await w.getByText("Lưu phiên bản", { exact: true }).press("Enter");
    await expect(w.getByText(/Khách giả lập/)).toBeVisible();
    await w.getByLabel("Cách thứ nhất").fill("Mốc " + lane);
    await w.getByText("Lưu phiên bản", { exact: true }).press("Enter");
    await expect(w.getByText("Đã lưu bản 2", { exact: true })).toBeVisible();
  }
  await page.evaluate(() => sessionStorage.clear());
  for (const lane of ["rap", "house", "final", "pop"]) {
    await project.selectOption(lane);
    await expect(w.getByLabel("Cách thứ nhất")).toHaveValue("Mốc " + lane);
    await expect(w.getByLabel("Phạm vi và thông tin còn thiếu")).toHaveValue(
      "Phạm vi " + lane,
    );
  }
  await w.getByText("Kiểm bản giao", { exact: true }).click();
  await expect(w.getByText(/Nghe bass.wav/)).toBeVisible();
  await w.getByText("Yêu cầu", { exact: true }).click();
  await w.getByText("Nháp trống").click();
  await expect(w.getByLabel("Nghe lớp")).toBeVisible();
});

test("T07 T12 T14 T15 T16 offline singer edits A B C deliver B @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(240000);
  page.setDefaultTimeout(22000);
  const errors: string[] = [],
    denied: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  await page.route("**/*", (r) => {
    const u = new URL(r.request().url());
    if (u.origin !== server.url || /gemini|ollama|embedding/.test(u.pathname)) {
      denied.push(u.pathname);
      return r.abort();
    }
    return r.continue();
  });
  await page.goto(server.url + "/learn/foundation/piece");
  const w = page.locator(".fd");
  const go = (name: string) =>
    w.getByRole("button", { name, exact: true }).press("Enter");
  const save = async (name: string, rev: number) => {
    await w.getByLabel("Tên bản").fill(name);
    await go("Lưu phiên bản");
    await expect(
      w.getByText("Đã lưu bản " + rev, { exact: true }),
    ).toBeVisible();
  };
  await w.getByLabel("Kick 1", { exact: true }).press("Enter");
  await w.getByLabel("Bass 1", { exact: true }).selectOption("1");
  await w.getByLabel("Giai điệu 1", { exact: true }).selectOption("3");
  await w.getByLabel("Hợp âm · bậc").selectOption("1");
  await w.getByText("Nhân 4 → 8 ô").press("Enter");
  await w.getByText("Nhân 8 → 16 ô").press("Enter");
  await go("Lưu nháp");
  await w.getByText("Dùng bản đã lưu để sản xuất").press("Enter");
  await w.getByLabel("Từ bản 16 ô").selectOption("1");
  await w
    .getByLabel("Người nghe và mục tiêu")
    .fill("Đệm cho ca sĩ, giữ không gian");
  await w.getByLabel("Cần hỏi lại").fill("PRIVATE_LOCAL_ONLY");
  await w.getByLabel("Vị trí 1").fill("5");
  await w.getByLabel("Vị trí 1").press("Enter");
  await go("Nhịp");
  await w
    .getByRole("combobox", { name: "Hi-hat" })
    .selectOption({ label: "8 bước" });
  await go("Bố cục");
  await expect(w.getByText(/Đủ độ dài demo/)).toBeVisible();
  await save("Demo", 1);
  await go("Thêm đoạn");
  await go("Tình huống");
  await expect(w.getByText(/Khách giả lập/)).toContainText("câu cuối");
  await save("A", 2);
  await go("Mix");
  await go("Giữ A");
  await w.getByLabel("Pan %").last().fill("40");
  await w.getByLabel("Pan %").last().press("Enter");
  for (const n of [1, 2]) {
    await w.getByText(new RegExp("Mốc " + n + " ·")).press("Enter");
    for (const k of ["1", "2"]) {
      await page.keyboard.press(k);
      await expect(w.locator("output[aria-live]")).toContainText(
        (k === "1" ? "A" : "B") + " · ",
      );
      await page.keyboard.press("Escape");
    }
  }
  await go("Tình huống");
  await w
    .getByLabel("Nhận hoặc từ chối")
    .fill("Dời đường dẫn, giữ hat ở điệp khúc");
  await go("Kiểm bản giao");
  await go("Kết xuất và đo lại");
  await expect(w.getByText(/Đã đọc WAV/)).toContainText("96.00 s");
  const quiet = w.getByLabel(/Tôi đã kiểm khoảng im/);
  if (await quiet.count()) await quiet.check();
  await expect(w.getByText(/Đủ kiểm tra định dạng/)).toBeVisible();
  await save("B", 3);
  const wav = page.waitForEvent("download");
  await go("Xuất WAV");
  const old = info.outputPath("B.wav");
  await (await wav).saveAs(old);
  await w.getByLabel("Đối chiếu WAV").setInputFiles(old);
  await expect(w.getByText(/Đang đọc trên máy/)).toHaveCount(0);
  await expect(w.getByText(/Khác phiên bản/)).toHaveCount(0);
  await w.getByLabel("Mức tổng dB").fill("-4");
  await w.getByLabel("Mức tổng dB").press("Enter");
  await expect(w.getByText(/Cần kiểm lại bản hiện tại/)).toBeVisible();
  await w.getByLabel("Đối chiếu WAV").setInputFiles(old);
  await expect(w.getByText(/Khác phiên bản/)).toBeVisible();
  await save("C", 4);
  await go("Tốt nghiệp");
  await w.getByLabel("Chốt bản giao").selectOption("3");
  await w.getByText("Nghe bản giao", { exact: true }).press("Enter");
  await expect(w.getByText(/Bản giao 3 ·/)).toBeVisible();
  await page.keyboard.press("Escape");
  for (const [title, value] of Object.entries({
    "Vai trò": "Phối khí",
    "Yêu cầu": "Chừa chỗ hát",
    "Thay đổi sau phản hồi": "Dời câu dẫn",
    "Bài học": "Kiểm ở hai mốc",
    "Ghi chú giao": "Bản B",
    "Nguồn âm và quyền": "Âm tự tổng hợp",
    "Phạm vi chia sẻ": "Nội bộ",
  })) {
    await w.getByLabel(title, { exact: true }).fill(value);
  }
  await w.getByLabel(/Tôi có quyền/).check();
  for (const [width, height] of [
    [1280, 720],
    [1440, 900],
  ]) {
    await page.setViewportSize({ width, height });
    await w.getByText(/Xuất hồ sơ/).focus();
    await expect(w.getByText(/Xuất hồ sơ/)).toBeInViewport();
    expect(
      await page.evaluate(
        () =>
          document.documentElement.scrollWidth <= innerWidth &&
          document.documentElement.scrollHeight <= innerHeight,
      ),
    ).toBe(true);
    await page.screenshot({
      path: info.outputPath("delivery" + width + ".png"),
    });
  }
  const dl = page.waitForEvent("download");
  await go("Xuất hồ sơ và bản giao ZIP");
  const path = info.outputPath("delivery.zip");
  await (await dl).saveAs(path);
  const zip = readFileSync(path);
  expect(zip.includes(readFileSync(old))).toBe(true);
  expect(zip.includes(Buffer.from("PRIVATE_LOCAL_ONLY"))).toBe(false);
  const pinned = page.waitForEvent("download");
  await go("Xuất WAV");
  const actual = info.outputPath("chosen.wav");
  await (await pinned).saveAs(actual);
  expect(readFileSync(actual).equals(readFileSync(old))).toBe(true);
  await save("Hồ sơ", 5);
  await page.reload();
  await expect(w.getByLabel("Chốt bản giao")).toHaveValue("3");
  await expect(
    w.getByLabel("Chốt bản giao").locator("option").nth(4),
  ).toContainText("C");
  const clean = await page.context().browser()!.newContext();
  try {
    const reopened = await clean.newPage();
    await reopened.goto(server.url + "/learn/foundation/production");
    await expect(reopened.getByLabel("Chốt bản giao")).toHaveValue("3");
    await reopened.getByText("Nghe bản giao", { exact: true }).press("Enter");
    await expect(reopened.getByText(/Bản giao 3 ·/)).toBeVisible({
      timeout: 20000,
    });
  } finally {
    await clean.close();
  }
  expect(errors).toEqual([]);
  expect(denied).toEqual([]);
});

test("T01 T02 same major recipe then two independent keyboard scales @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(100000);
  const w = page.locator(".fd");
  for (const seed of [2, 4, 2000, 2002]) {
    await page.goto(
      server.url + "/learn/foundation/practice?skill=scale&seed=" + seed,
    );
    await w.getByText("Nghe Âm chủ", { exact: true }).press("Enter");
    await expect(w.getByText("Nghe Âm chủ ✓")).toBeVisible();
    if (seed < 2000) {
      for (const [i, n] of [2, 2, 1, 2, 2, 2, 1].entries())
        await w.getByLabel("Bước " + (i + 1)).selectOption(String(n));
    } else {
      for (const n of [0, 2, 4, 5, 7, 9, 11, 12])
        await w
          .getByLabel(
            new RegExp("MIDI " + (n + (seed === 2000 ? 64 : 60)) + "$"),
          )
          .press("Enter");
    }
    await w.getByText("Kiểm tra", { exact: true }).press("Enter");
    await expect(w.locator("p[role=status]")).toHaveAttribute(
      "data-passed",
      "true",
    );
    await expect(w.getByText(/Công thức nhớ đúng/)).toContainText("1/2");
    await expect(w.getByText(/tự dựng đúng/)).toContainText(
      (seed < 2000 ? 0 : seed === 2000 ? 1 : 2) + " đề phím",
    );
  }
  await page.screenshot({ path: info.outputPath("recipes.png") });
});

test("T03 equal four-bar evidence from grid and keyboard clips @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(90000);
  page.setDefaultTimeout(9000);
  const w = page.locator(".fd");
  await page.goto(server.url + "/learn/foundation/piece");
  const grid = [1, 4, 1, 4];
  const bar = async (j: number) => {
    const cell = w.getByRole("button", { name: "Ô " + (j + 1), exact: true });
    await expect(cell).toBeEnabled();
    await cell.press("Enter");
    await expect(cell).toHaveAttribute("aria-pressed", "true");
  };
  async function save() {
    const saved = page.waitForResponse(
      (r) =>
        r.request().method() === "PUT" && r.url().includes("/foundation/piece"),
    );
    await w
      .getByRole("button", { name: "Lưu nháp", exact: true })
      .press("Enter");
    const r = await saved;
    expect(r.ok()).toBe(true);
    const data = await r.json();
    await expect(w.getByText(/Đã lưu nháp/)).toBeVisible();
    return data.at(-1);
  }
  for (const [j, n] of grid.entries()) {
    await bar(j);
    await w.getByLabel("Hợp âm · bậc").selectOption(String(n));
    await w.getByLabel("Bass 1", { exact: true }).selectOption("1");
  }
  await w.getByText("Sửa và xuất", { exact: true }).press("Enter");
  await w.getByLabel("Vì sao chuyển hợp âm").fill("Giữ Đô giữa I và IV");
  const a = await save();
  expect(a.milestones[2].observed).toBe(true);
  expect(a.evidence[5].observed).toBe(true);
  for (const [j, n] of grid.entries()) {
    await w.getByText("Phòng phím", { exact: true }).press("Enter");
    await w
      .getByRole("combobox", { name: "Bậc", exact: true })
      .selectOption(String(n));
    await expect(w.locator("output")).toContainText(
      n === 1 ? "Đô C 48" : "Fa F 53",
    );
    await w.getByText(/Chọn ô nhận/).press("Enter");
    await bar(j);
    await w.getByLabel("Hợp âm · bậc").selectOption("0");
    await w.getByText("Đặt vào ô này").press("Enter");
    const b = await save();
    expect(b.data.bars[j].clip.layer).toBe("voicing");
    if (j === 3) {
      expect(
        b.data.bars
          .slice(0, 4)
          .every((v: { harmony: number }) => v.harmony === 0),
      ).toBe(true);
      expect(b.milestones[2]).toEqual(a.milestones[2]);
      expect(b.evidence[5]).toEqual(a.evidence[5]);
    }
  }
  await page.reload();
  await w.getByText("Mốc dự án", { exact: true }).press("Enter");
  await w.getByLabel("Sản phẩm").selectOption("2");
  await expect(w.getByText(/Nền \[1, 4, 1, 4\]/)).toBeVisible();
  await expect(w.getByText("Xác nhận thay đoạn")).toHaveCount(0, {
    timeout: 1500,
  });
  await w.getByText("Nghe đoạn này", { exact: true }).press("Enter");
  await page.keyboard.press("Escape");
  await page.screenshot({ path: info.outputPath("equal.png") });
});

test("T04 line transfer, replace last note, undo, reload and flag non-diatonic note @pc", async ({
  page,
  server,
}) => {
  test.setTimeout(90000);
  page.setDefaultTimeout(9000);
  const w = page.locator(".fd");
  for (const [i, pitch] of [64, 67, 65, 66].entries()) {
    await page.goto(
      server.url + "/learn/foundation/practice?skill=repair&seed=14",
    );
    await w.getByLabel("Vị trí sai").selectOption("4");
    await w.getByLabel(new RegExp("MIDI " + pitch + "$")).press("Enter");
    await w.getByText(/Chọn ô nhận/).press("Enter");
    const cell = w.getByRole("button", {
      name: i ? "Ô 2" : "Ô 1",
      exact: true,
    });
    await expect(cell).toBeEnabled();
    await cell.press("Enter");
    await expect(cell).toHaveAttribute("aria-pressed", "true");
    const transfer = w.getByText(
      i > 1 ? "Xác nhận thay đoạn" : "Đặt vào ô này",
    );
    await transfer.press("Enter");
    if (i === 2) {
      await w.getByText("Hoàn tác", { exact: true }).click();
      await expect(w.getByText(/Đoạn giữ nguyên/)).toContainText(
        "MIDI 67 · phách 4 · xung 1440",
      );
      await transfer.press("Enter");
    }
    await w.getByText("Sửa và xuất", { exact: true }).press("Enter");
    await w.getByLabel("Ô đã sửa").selectOption("2");
    const saved = page.waitForResponse(
      (r) =>
        r.request().method() === "PUT" && r.url().includes("/foundation/piece"),
    );
    await w
      .getByRole("button", { name: "Lưu nháp", exact: true })
      .press("Enter");
    const result = (await (await saved).json()).at(-1);
    expect(result.data.bars[i ? 1 : 0].clip.notes.at(-1)).toMatchObject({
      pitch,
      tick: 1440,
      length: 400,
    });
    if (i >= 2) expect(result.milestones[1].observed).toBe(i === 2);
    await expect(w.getByText(/Đã lưu nháp/)).toBeVisible();
    await page.reload();
    await expect(w.getByText(/Đoạn giữ nguyên/)).toContainText(
      "MIDI " + pitch + " · phách 4 · xung 1440",
    );
    if (i === 3)
      await expect(w.getByText(/Ngoài giọng ở xung/)).toContainText("1440");
  }
});
