import { test } from "./server";
import { expect, type Page } from "@playwright/test";

async function layout(page: Page, path: string, wide = false, zoom = 1) {
  await page.setViewportSize(
    wide ? { width: 1920, height: 1080 } : { width: 1366, height: 768 },
  );
  await page.evaluate((z) => {
    document.documentElement.style.zoom = String(z);
  }, zoom);
  await page.screenshot({ path });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth - window.innerWidth,
    ),
  ).toBeLessThanOrEqual(2);
}

test("T02 T07 T08 shared destination and real time @pc", async ({
  page,
  server,
}, info) => {
  await page.goto(server.url + "/today");
  const ui = page.locator(".study10"),
    start = ui.locator("a.action10");
  await ui.getByLabel("Bạn đang có gì").selectOption("Vòng lặp");
  await expect(start).toHaveAttribute("href", "/learn/self/P06.01");
  await layout(page, info.outputPath("today.png"));
  await page.goto(server.url + "/learn");
  await page.getByRole("button", { name: "Bổ trợ" }).press("Enter");
  await expect(start).toHaveAttribute("href", "/learn/self/P06.01");
  await ui.getByLabel("Bạn đang có gì").selectOption("Đổi hòa âm");
  await expect(start).toHaveAttribute("href", "/learn/self/A01.10");
  await expect(ui.getByText("A01.01", { exact: true })).toBeVisible();
  await page.goto(server.url + "/learn/self");
  const filters=page.getByRole("button",{name:/Mục tiêu & Bộ lọc/})
  await filters.press("Enter")
  await page.getByLabel("Thời gian tối đa").selectOption("15");
  await expect(page.getByText(/Chỉ có 15 phút/)).toBeVisible();
  await page.getByLabel("Thể loại · đổi").selectOption("Trap");
  await page.getByRole("dialog").getByText("Xóa mọi bộ lọc").click();
  await filters.press("Enter")
  await expect(page.getByLabel("Thời gian tối đa")).toHaveValue("0");
  await filters.press("Enter")
  const chapters=page.getByRole("navigation",{name:"Danh sách 35 chương"}).getByRole("button")
  await expect(chapters).toHaveCount(35)
  const ids=new Set<string>()
  for(const chapter of await chapters.all()){
    await chapter.press("Enter")
    await expect(chapter).toHaveAttribute("aria-current","true")
    for (const id of await page.locator('[id^="unit-"]').evaluateAll(els=>els.map(x=>x.id)))ids.add(id)
  }
  expect(ids.size).toBe(350)
});

import { wave24 } from "../src/pcm10";
function wav(seconds: number, f = 200) {
  const pcm = new Float32Array(seconds * 44100);
  for (let i = 0; i < pcm.length; i++)
    pcm[i] = 0.2 * Math.sin((i * 2 * Math.PI * f) / 44100);
  return {
    name: "private-track.wav",
    mimeType: "audio/wav",
    buffer: Buffer.from(wave24([pcm], 44100)),
  };
}
async function openProject(page: Page, title: string) {
  const ui = page.locator(".work16");
  await ui.getByLabel("Hồ sơ làm nhạc").fill("Nhóm A");
  await ui.getByLabel("Tên dự án").fill(title);
  await ui.getByText("Mở hoặc tạo dự án").click();
  await expect(ui.getByText("Đổi dự án")).toBeEnabled();
  return ui;
}
test("T01 beat and T12 concurrent drafts @pc", async ({
  page,
  server,
  context,
}, info) => {
  await page.goto(server.url + "/today");
  await page
    .locator(".study10")
    .getByLabel("Bạn đang có gì")
    .selectOption("Chưa cài");
  await page.locator(".study10 a.action10").click();
  const ui = page.locator(".work16");
  const pad = ui.getByLabel("Vỗ ở phách 4");
  await layout(page, info.outputPath("beat.png"));
  await ui.getByText("Nghe A", { exact: true }).press("Enter");
  await expect(ui.locator("[data-here=true]")).toHaveCount(1);
  await pad.press("Space");
  await ui.getByText("Nghe B", { exact: true }).click();
  await expect(ui.locator("[data-here=true]")).toHaveCount(1);
  await ui.getByText("Dừng", { exact: true }).click();
  await openProject(page, "Nhịp");
  await ui.getByText("Lưu phiên bản").click();
  await expect(ui.getByRole("status")).toContainText("Đã lưu bản 1");
  await page.reload();
  await expect(pad).toHaveAttribute("aria-pressed", "false");
  const two = await context.newPage();
  await two.goto(page.url());
  await two.getByLabel("Vỗ ở phách 1").click();
  await ui.getByLabel("Vỗ ở phách 3").click();
  await ui.getByText("Lưu phiên bản").click();
  await expect(ui.getByRole("status")).toContainText("Đã lưu bản 2");
  await two.getByText("Lưu phiên bản").click();
  await expect(two.getByRole("alert")).toContainText("Sổ vừa thay đổi");
  await expect(two.getByLabel("Vỗ ở phách 1")).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await two.close();
  await ui.getByText("Đặt lại B và ẩn gợi ý").click();
  await expect(ui.getByText("Hiện gợi ý")).toBeVisible();
});

test("B2 return to same demo and T11 local WAV evidence @pc", async ({
  page,
  server,
}, info) => {
  await page.goto(server.url + "/learn/demo");
  const ui = await openProject(page, "Bài mới");
  await ui.getByLabel("Bố cục và mốc").fill("0:12 bắt đầu câu");
  await ui.getByText("Lưu và sang bước sau").click();
  await expect(ui.getByRole("status")).toContainText("Đã lưu bản 1");
  await ui.getByText(/Mở bài P06.04/).click();
  await expect(page.locator(".self > .snav")).toContainText("nhóm a / bài mới");
  await page.getByText(/Quay lại dự án/).click();
  await expect(ui.getByLabel("Mốc và dấu hiệu")).toBeVisible();
  await layout(page, info.outputPath("demo.png"), true, 1.25);
  await ui.getByLabel("WAV A", { exact: true }).setInputFiles(wav(61));
  await expect(ui.locator("audio")).toHaveCount(1);
  await ui
    .getByLabel("WAV B", { exact: true })
    .setInputFiles({ ...wav(61), name: "copy.wav" });
  await expect(ui.getByText(/Trùng nội dung/)).toBeVisible();
  await ui.getByLabel("WAV B", { exact: true }).setInputFiles(wav(65));
  await expect(ui.locator("audio")).toHaveCount(2);
  await ui.getByLabel("Mốc phát chung (m:ss)").fill("1:02");
  await ui.getByRole("button", { name: "Nghe A từ mốc" }).click();
  await expect(ui.getByRole("alert")).toContainText("nằm ngoài");
  await ui.getByLabel("Mốc phát chung (m:ss)").fill("0:12");
  await ui.getByRole("button", { name: "Nghe A từ mốc" }).click();
  const a = ui.locator("audio").first(),
    b = ui.locator("audio").last();
  await expect
    .poll(() =>
      a.evaluate(
        (node) =>
          node instanceof HTMLAudioElement &&
          !node.paused &&
          node.currentTime >= 12,
      ),
    )
    .toBe(true);
  await ui.getByRole("button", { name: "Nghe B từ mốc" }).press("Enter");
  await expect
    .poll(() =>
      b.evaluate(
        (node) =>
          node instanceof HTMLAudioElement &&
          !node.paused &&
          node.currentTime >= 12,
      ),
    )
    .toBe(true);
  await expect
    .poll(() =>
      a.evaluate((node) => node instanceof HTMLAudioElement && node.paused),
    )
    .toBe(true);
  await ui.getByRole("button", { name: "Dừng nghe WAV" }).click();
  await expect
    .poll(() =>
      b.evaluate((node) => node instanceof HTMLAudioElement && node.paused),
    )
    .toBe(true);
  await ui.getByRole("button", { name: "Lưu phiên bản" }).click();
  await expect(ui.getByRole("status")).toContainText("Đã lưu bản 2");
  await page.reload();
  await expect(ui.getByText(/Chỉ còn số đo/)).toHaveCount(2);
  await expect(ui.locator("audio")).toHaveCount(0);
  await expect(ui.getByLabel("Mốc phát chung (m:ss)")).toHaveValue("0:12");
  await expect(ui.getByRole("button", { name: "Nghe A từ mốc" })).toHaveCount(
    0,
  );
  await ui.getByText("← Hôm nay").click();
  await expect(page.locator(".study10 a.action10")).toHaveAttribute(
    "href",
    "/learn/demo",
  );
});

import { readFile } from "node:fs/promises";
async function markdown(page: Page, button: string) {
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: button }).click();
  return readFile(await (await download).path(), "utf8");
}
test("T10 T11 T13 simulated singer to portfolio, no approvals transferred @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(75000);
  page.setDefaultTimeout(6000);
  await page.goto(server.url + "/studio/portfolio");
  await page.getByRole("link", { name: "Phối cho ca sĩ · Mô phỏng" }).click();
  const ui = await openProject(page, "Bản riêng");
  async function fill(values: Record<string, string>) {
    for (const [label, value] of Object.entries(values))
      await ui.getByLabel(label, { exact: true }).fill(value);
  }
  async function next(n: number) {
    await ui.getByText("Lưu và sang bước sau").click();
    await expect(ui.getByRole("status")).toContainText("Đã lưu bản " + n);
  }
  const save = ui.getByRole("button", { name: "Lưu phiên bản" });
  await ui.getByRole("button", { name: "4 · Phản hồi" }).click();
  await expect(ui.getByText(/Giữ tempo/)).toHaveCount(0);
  await ui.getByRole("button", { name: "1 · Nhận yêu cầu" }).click();
  await ui.getByLabel("Vai trò của bạn").selectOption("Phối khí");
  await ui
    .getByRole("combobox", { name: "Tư liệu", exact: true })
    .selectOption("Tự thu");
  await ui.getByLabel(/Có hẹn giao/).selectOption("Có hẹn");
  await fill({
    "Nguồn và quyền sử dụng": "C:\\Users\\Test\\private.wav",
    "Số vòng sửa": "1",
    "Các bản cần giao": "Có giọng, tập hát",
    "Thời hạn dự kiến": "Cuối tuần",
    "Ca sĩ sẽ dùng bản nghe thử để làm gì?": "Tập",
    "Câu hỏi cần làm rõ trước khi nhận việc": "Cần tông nào?",
    "Điều cần xác nhận trước khi bắt đầu": "Nguồn",
  });
  await next(1);
  await fill({
    "Dịch vụ": "Phối khí",
    "Số tiền luyện báo giá": "333333",
    "Đơn vị tiền": "VND",
    "Phần đã gồm": "1 vòng",
    "Ngoài phạm vi": "Thu lại",
    "Mốc duyệt": "Thứ Ba",
    "Lịch giao": "Thứ Sáu",
    "Xử lý sửa thêm": "Hỏi lại",
  });
  await ui.getByText("Xem trước đề xuất · chỉ để tập").click();
  await expect(ui.getByText(/333333/)).toBeVisible();
  await next(2);
  await fill({
    "Mốc chung của A và B": "0:25",
    "Ưu điểm nghe được ở A và B": "A thoáng, B dày",
    "Đánh đổi khi chọn hướng": "Ít lớp",
  });
  await ui
    .getByRole("combobox", { name: "Mức nghe", exact: true })
    .selectOption("Đã cân mức");
  await ui.getByLabel("Quyết định ban đầu").selectOption("Giữ B");
  await next(3);
  await page.reload();
  await expect(ui.getByText(/Giữ tempo/)).toBeVisible();
  await layout(page, info.outputPath("feedback.png"));
  await fill({
    "Có thể làm ngay trong vòng sửa": "Giảm vang",
    "Phải hỏi lại điều gì?": "Có thu lại?",
    "Việc phát sinh và thời gian": "Thêm một ngày",
    "Quyết định về lịch và phạm vi": "Xin duyệt",
  });
  await ui.getByText(/Người nghe 1 ·/).click();
  await ui.getByLabel(/Phiên bản được nghe · phiếu 1/).selectOption("3");
  await ui
    .getByRole("combobox", { name: "So A/B", exact: true })
    .selectOption("Không phân biệt được");
  await next(4);
  await fill({
    "Ký hiệu bản C": "mix-c",
    "Một thay đổi so với bản đầu": "Giảm vang",
    "Mốc đã sửa (m:ss)": "0:25",
    "Mốc khác (m:ss)": "0:42",
    "Bản có giọng · ký hiệu": "v1",
    "Ghi công (credit) và giới hạn chia sẻ": "private@local",
    "Kết quả nghe lại tại mốc sửa": "Rõ chữ",
    "Tác dụng phụ nghe được hoặc chưa rõ": "Khô hơn",
    "Vì sao giữ hoặc bỏ thay đổi?": "Nghe rõ ở mức nhỏ",
    "Điều chưa kiểm": "Loa khác",
  });
  await ui.getByLabel("Quyết định sau sửa").selectOption("Giữ bản C");
  await ui.getByLabel("Mở thử bản có giọng").selectOption("Mở được");
  await expect(ui.getByRole("note")).toContainText("không giọng");
  await expect(ui.getByRole("note")).toContainText("stems");
  await fill({
    "Bản không giọng · ký hiệu": "inst",
    "Danh sách stems đã hẹn": "drums, lead",
  });
  await ui.getByLabel("Mở thử bản không giọng").selectOption("Mở được");
  await ui.getByLabel("Mở và ghép thử stems").selectOption("Mở được");
  await expect(ui.getByRole("note")).toContainText("Đủ bảng kê do bạn tự kiểm");
  await next(5);
  await page.reload();
  await expect(ui.locator("pre")).toContainText("0:42");
  await expect(ui.getByText(/Người nghe 1 · Bản 3 · Phiếu nháp/)).toBeVisible();
  await expect(save).toBeDisabled();
  const out = await markdown(page, "Xuất Portfolio Markdown");
  expect(out).toContain("Giữ bản C");
  expect(out).not.toMatch(/private|333333|Users|Bản riêng|Nhóm A/i);
  for (const n of [1, 2]) {
    await ui.getByText(new RegExp("Người nghe " + n + " ·")).click();
    const sheet = await markdown(page, "Xuất phiếu trống " + n);
    expect(sheet).toContain("Không phân biệt được");
    expect(sheet).toContain("Độ rõ lời");
    expect(sheet).not.toContain("mix-c");
  }
  await ui.getByText("5 · Thử C và chọn bản giao").click();
  await expect(ui.getByLabel("Ký hiệu bản C")).toHaveValue("mix-c");
  await expect(ui.getByLabel("Mốc đã sửa (m:ss)")).toHaveValue("0:25");
});

test("T13 separate opt-in ledgers for paid and free work @pc", async ({
  page,
  server,
}) => {
  await page.goto(server.url + "/studio/paid");
  const ui = await openProject(page, "Hợp tác");
  await ui.getByLabel("Đã nhận tiền").fill("2026-01-01");
  await ui.getByRole("button", { name: "Lưu phiên bản" }).click();
  await expect(ui.getByRole("status")).toContainText("Đã lưu bản 1");
  await page.reload();
  await expect(ui.getByLabel("Đã nhận tiền")).toHaveValue("2026-01-01");
  await page.goto(server.url + "/studio/free");
  await openProject(page, "Hợp tác");
  await expect(ui.getByLabel("Đã nhận tiền")).toHaveCount(0);
  await expect(ui.getByLabel("Đã giao bài")).toHaveValue("");
  const link = ui.getByRole("checkbox");
  await expect(link).not.toBeChecked();
  await expect(
    ui.getByRole("button", { name: "Lưu phiên bản" }),
  ).toBeDisabled();
  await link.check();
  await ui.getByLabel("Đã giao bài").fill("2026-01-02");
  await ui.getByRole("button", { name: "Lưu phiên bản" }).click();
  await expect(ui.getByRole("status")).toContainText("Đã lưu bản 1");
  await page.goto(server.url + "/studio/paid");
  await expect(ui.getByLabel("Đã giao bài")).toHaveValue("");
});

import { listen } from "./listen";
test("T04 four actual warm-ups do not complete a project @pc", async ({
  page,
  server,
}) => {
  test.setTimeout(60000);
  await page.goto(server.url + "/learn/demo");
  const ui = await openProject(page, "Đang viết");
  await ui.getByLabel("Bố cục và mốc").fill("0:28 đổi đoạn");
  await ui.getByRole("button", { name: "Lưu phiên bản" }).click();
  await expect(ui.getByRole("status")).toContainText("Đã lưu bản 1");
  await page.goto(server.url + "/today");
  await page.locator(".hero .cta").click();
  await page.getByRole("button", { name: "Nghe mẫu", exact: true }).click();
  await page.getByLabel("Sang trái").click();
  await expect(page.getByText("Đã lưu nháp")).toBeVisible();
  await page.getByText("Kiểm tra bài", { exact: true }).click();
  await expect(page.getByText(/Đạt mục tiêu/).first()).toBeVisible();
  await page.locator("nav a[href='/practice']").click();
  for (let i = 1; i <= 3; i++) {
    await listen(page);
    await page.getByText("X giống A", { exact: true }).click();
    await expect(page.locator(".quests")).toContainText(i + "/3");
    if (i < 3) await page.getByText("Lượt mới", { exact: true }).click();
  }
  await page.goto(server.url + "/today");
  await expect(page.locator(".plan")).toContainText("100% khởi động");
  await expect(page.locator(".study10")).toContainText("Phát triển ý");
  await expect(page.locator(".study10")).toContainText("bản 1");
  await expect(page.locator(".study10")).not.toContainText("4/4");
  await page.locator(".study10 a.action10").click();
  await expect(ui.getByLabel("Bố cục và mốc")).toHaveValue("0:28 đổi đoạn");
});

test("T15 failed save, audio lifecycle, no device and keyboard @pc", async ({
  page,
  server,
}, info) => {
  await page.goto(server.url + "/learn/try");
  const ui = await openProject(page, "Khôi phục");
  await ui.getByLabel("Vỗ ở phách 4").press("Space");
  await page.route("**/projects16/save", (r) => r.abort(), { times: 1 });
  const save = ui.getByRole("button", { name: "Lưu phiên bản" });
  await save.press("Enter");
  await expect(ui.getByRole("alert")).toContainText("Chưa xác nhận lưu");
  await expect(ui.getByRole("status")).not.toContainText("Đã lưu bản");
  await page.evaluate(() => (document.documentElement.style.zoom = "1.25"));
  await ui.getByRole("alert").scrollIntoViewIfNeeded();
  await layout(page, info.outputPath("error.png"), false, 1.25);
  await save.press("Enter");
  await expect(ui.getByRole("status")).toContainText("Đã lưu bản 1");
  await page.evaluate(() =>
    window.addEventListener(
      "daw-audio-state",
      (e) =>
        (document.body.dataset.sound = String(
          (e as CustomEvent).detail.active,
        )),
    ),
  );
  await ui.getByText("Nghe A", { exact: true }).press("Enter");
  await expect(page.locator("body")).toHaveAttribute("data-sound", "true");
  await ui.getByText("← Hôm nay").press("Enter");
  await expect(page.locator("body")).toHaveAttribute("data-sound", "false");
  await page.addInitScript(() => {
    Object.defineProperty(window, "AudioContext", {
      value: class {
        constructor() {
          throw Error("no device");
        }
      },
    });
  });
  await page.goto(server.url + "/learn/try");
  await ui.getByText("Nghe B", { exact: true }).press("Enter");
  await expect(ui.getByRole("alert")).toContainText("Không phát được");
  await ui.getByText("Dừng", { exact: true }).press("Enter");
  await ui.getByText("← Hôm nay").press("Enter");
  await expect(page.locator(".study10 a.action10")).toBeVisible();
});

import { initialSong } from "../src/songCourse";

test("T03 T09 actual notebook with draft and due reminder across tabs @pc", async ({
  page,
  server,
}, info) => {
  page.setDefaultTimeout(8000);
  const book = { profile: "QA", project: "Đúng sổ" };
  const entry = {
    unit: "Z01.01",
    version: 91,
    brief: 1,
    help: 0,
    state: "submitted",
    marker: "đối chiếu",
    choice: "own",
    reason: "ca thử",
    result: "tự khai",
    confidence: "thử nghiệm",
    product: "fixture",
    files: [],
    ratings: [1, -1, -1, -1, 1, -1],
    context: "giả thuyết",
    feedback: "",
    timing: "",
    independent: false,
    answers: [
      {
        prompt: "Tên đầu nghe, tình trạng click và điều xảy ra sau Stop",
        value: "bằng chứng thử",
      },
    ],
  };
  let saved = "";
  for (const parent of [0, 1]) {
    const r = await page.request.put(server.url + "/api/v1/self/save", {
      headers: { "x-classroom": "1" },
      data: {
        ...book,
        parent,
        entry: { ...entry, state: parent ? "checked" : "submitted" },
      },
    });
    expect(r.status()).toBe(200);
    saved = (await r.json()).at(-1).saved;
  }
  await page.goto(server.url + "/learn/self/Z01.02");
  const ui = page.locator(".self");
  await ui.getByLabel("Hồ sơ làm nhạc").fill(book.profile);
  await ui.getByLabel("Tên dự án").fill(book.project);
  await ui.getByRole("button", { name: "Mở sổ trên máy" }).click();
  await ui.getByText("Có hướng dẫn", { exact: true }).click();
  await ui.getByText("Bước tiếp theo", { exact: true }).click();
  await ui.getByText("Lưu nháp", { exact: true }).click();
  await expect(ui.getByRole("status")).toContainText("đã lưu");
  await page.clock.setFixedTime(new Date(Date.parse(saved) + 48 * 3600000));
  for (const route of ["/today", "/learn"]) {
    await page.goto(server.url + route);
    if (route === "/learn")
      await page.getByRole("button", { name: "Bổ trợ" }).press("Enter");
    const panel = page.locator(".study10");
    await expect(panel.locator("a.action10")).toContainText(
      "Tiếp tục · Z01.02",
    );
    await expect(panel).toContainText("Bước 2");
    await expect(panel).toContainText("Chuyển sang ôn · Z01.01 · 48 giờ");
  }
  await page
    .locator(".study10")
    .getByLabel("Bạn đang có gì")
    .selectOption("Luyện tai riêng");
  await expect(page.locator(".study10 a.action10")).toHaveAttribute(
    "href",
    "/practice/ear",
  );
  await page.getByText("Mở lại · Z01.02").click();
  await expect(page.locator(".self > .snav")).toContainText("QA / Đúng sổ");
  await layout(page, info.outputPath("resume.png"), true);
});
test("T05 T06 first song counts and stale labels @pc", async ({
  page,
  server,
}) => {
  const song = initialSong();
  song.steps.forEach((s) => (s.mark = "checked"));
  song.steps[9].mark = "submitted";
  const request = {
    profile: "QA",
    project: "Bài",
    revision: 0,
    song,
    operation: "00000000-0000-0000-0000-000000000001",
  };
  const write = () =>
    page.request.put(server.url + "/api/v1/songs", {
      headers: { "x-classroom": "1" },
      data: request,
    });
  expect((await write()).ok()).toBe(true);
  await page.goto(server.url + "/learn/song");
  await page.getByLabel("Hồ sơ làm nhạc").fill("QA");
  await page.getByLabel("Tên bài", { exact: true }).fill("Bài");
  await page.getByText("Tạo hoặc mở bài").click();
  const ui = page.locator(".songDesk");
  await expect(ui).toContainText("9 đã tự kiểm, 1 chờ tự kiểm");
  await ui.getByLabel("Đoạn trên Playlist").fill("Đoạn mới");
  await expect(ui).toContainText("10 cần kiểm lại");
  await ui.getByText("Lưu và tiếp tục", { exact: true }).click();
  await expect(ui).toContainText("Chặng 1/10");
  song.steps[9].mark = "skipped";
  request.revision = 1;
  request.operation = "00000000-0000-0000-0000-000000000002";
  expect((await write()).status()).toBe(422);
  song.steps[9].note = "Không thu giọng trong bài này";
  expect((await write()).ok()).toBe(true);
});

test("T12 T14 explicit legacy portfolio link does not merge profiles @pc", async ({
  page,
  server,
}) => {
  page.setDefaultTimeout(6000);
  await page.goto(server.url + "/studio/portfolio");
  await page.getByLabel("Tên dự án").fill("Hồ sơ cũ");
  await page.getByLabel("Thể loại").fill("Trap");
  await page.getByText("Lưu hồ sơ").click();
  await expect(page.getByText("Đã lưu hồ sơ")).toBeVisible();
  await page.goto(server.url + "/learn/demo");
  const ui = await openProject(page, "Hồ sơ cũ");
  await ui.getByText("Chọn hồ sơ từ Portfolio").click();
  await expect(ui.getByLabel("Hồ sơ cũ cần liên kết")).toHaveValue("");
  await ui.getByLabel("Hồ sơ cũ cần liên kết").selectOption("Hồ sơ cũ");
  await ui.getByRole("button", { name: "Xác nhận liên kết" }).click();
  await ui.getByRole("button", { name: "Lưu phiên bản" }).click();
  await expect(ui.getByRole("status")).toContainText("Đã lưu bản 1");
  await page.reload();
  await expect(ui.getByText("Đã liên kết · Hồ sơ cũ")).toBeVisible();
  await ui.getByText("Đổi dự án").click();
  await ui.getByLabel("Hồ sơ làm nhạc").fill("Thứ hai");
  await ui.getByText("Mở hoặc tạo dự án").click();
  await expect(ui.getByText("Đã liên kết · Hồ sơ cũ")).toHaveCount(0);
  await expect(ui.getByText("thứ hai / hồ sơ cũ · Mới")).toBeVisible();
  await page.goto(server.url + "/studio/portfolio");
  await page.getByLabel("Hồ sơ dự án").selectOption("Hồ sơ cũ");
  await expect(page.getByLabel("Thể loại")).toHaveValue("Trap");
});

test("T02 demo goal asks for existing material instead of choosing harmony @pc", async ({
  page,
  server,
}) => {
  await page.goto(server.url + "/today");
  const panel = page.locator(".study10");
  await panel.getByText("Chọn lộ trình", { exact: true }).click();
  await panel.getByLabel("Mục tiêu hiện tại?").selectOption("Hoàn thiện demo");
  await panel.getByText("Áp dụng trên máy").click();
  await expect(panel.locator("a.action10")).toHaveAttribute(
    "href",
    "/learn/self?start=demo",
  );
  await panel.locator("a.action10").click();
  const catalog = page.locator(".self");
  await expect(
    catalog.getByRole("link", { name: "Bản thu", exact: true }),
  ).toHaveAttribute("href", "/learn/self/I04.09");
  await expect(
    catalog.getByRole("link", { name: "Bố cục", exact: true }),
  ).toHaveAttribute("href", "/learn/self/I08.01");
  await catalog.getByRole("link", { name: "Vòng lặp", exact: true }).click();
  await expect(page).toHaveURL(/learn\/self\/P06.01$/);
  await page.goto(server.url + "/learn");
  await page.getByRole("button", { name: "Bổ trợ" }).press("Enter");
  await expect(panel.locator("a.action10")).toHaveAttribute("href", /P06.01/);
});

test("T14 first request save, download, review and recover through Profile @pc", async ({
  page,
  server,
}) => {
  const key = { profile: "pc", project: "first", kind: "beat" };
  const response = await page.request.post(
    server.url + "/api/v1/projects16/save",
    {
      headers: { "x-classroom": "1" },
      data: {
        ...key,
        revision: 0,
        linked: false,
        operation: "00000000-0000-0000-0000-000000000003",
        data: { stage: 0, answers: [], pads: [1, 0, 0, 0], waves: [] },
      },
    },
  );
  expect(response.status()).toBe(200);
  await page.goto(server.url + "/profile");
  const downloaded = page.waitForEvent("download");
  await page.getByRole("button", { name: "Tải bản sao", exact: true }).click();
  const zip = await downloaded;
  await page
    .getByLabel("Kiểm tra bản sao")
    .setInputFiles({
      name: "qa.zip",
      mimeType: "application/zip",
      buffer: await readFile(await zip.path()),
    });
  await expect(page.getByText("Đã kiểm tra tệp. Chưa phục hồi.")).toBeVisible();
  await expect(
    page.getByText("Phiên bản dự án thực hành").locator(".."),
  ).toContainText("1");
  await page
    .getByRole("button", { name: "Xác nhận tạo bản phục hồi riêng" })
    .click();
  await expect(page.getByText("Đã tạo thư viện riêng.")).toBeVisible();
  await expect(
    page
      .locator("code")
      .filter({ hasText: /start-v2.cmd --copy [0-9a-f]{32}/ }),
  ).toBeVisible();
  const original = await page.request.post(
    server.url + "/api/v1/projects16/read",
    { headers: { "x-classroom": "1" }, data: key },
  );
  expect(await original.json()).toEqual(await response.json());
});
