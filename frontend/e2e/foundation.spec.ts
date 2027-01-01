import { test } from "./server";
import { expect } from "@playwright/test";
test("Foundation first session offline @pc", async ({ page, server }, info) => {
  await page.setViewportSize({ width: 1280, height: 720 });
  const ai: string[] = [];
  await page.route("**/*", (r) => {
    const url = r.request().url();
    if (/gemini|ollama|\/coach\//i.test(url)) ai.push(new URL(url).pathname);
    return url.startsWith(server.url) ? r.continue() : r.abort();
  });
  await page.goto(server.url + "/today");
  await page.getByRole("link", { name: /Buổi đầu FL/ }).press("Enter");
  await page.getByText("Bước tiếp").click();
  await page.getByText("Mất tiếng ở bước này?").click();
  await page.reload();
  await expect(
    page.getByRole("heading", { name: /Chọn một tiếng/ }),
  ).toBeVisible();
  await page.screenshot({ path: info.outputPath("start.png") });
  await page.getByText(/Bốn ô nhịp · bỏ/).click();
  const w = page.locator(".work16");
  await w.getByText(/100 BPM · nghe/).click();
  await w.getByText(/Trống trầm · bật/).click();
  await w.getByText("Nghe A", { exact: true }).press("Enter");
  await expect(w.locator("[data-here=true]")).toHaveCount(1);
  const pad = w.getByLabel("Vỗ ở phách 4");
  await pad.press("Space");
  await w.getByText("Hoàn tác", { exact: true }).click();
  await expect(pad).toHaveAttribute("aria-pressed", "true");
  await pad.press("Space");
  await w.getByText("Giữ B", { exact: true }).click();
  await w.getByLabel("Hồ sơ làm nhạc").fill("Thử");
  await w.getByLabel("Tên dự án").fill("Bốn ô");
  await w.getByText("Mở hoặc tạo dự án").click();
  await w.getByText("Lưu phiên bản").click();
  await expect(w.getByRole("status")).toContainText("Đã lưu bản 1");
  await page.reload();
  await expect(w.getByText("Giữ B ✓")).toBeVisible();
  await expect(pad).toHaveAttribute("aria-pressed", "false");
  await page.screenshot({ path: info.outputPath("beat.png") });
  expect(ai).toEqual([]);
});

test("Degree and hearing @pc", async ({ page, server }, info) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto(server.url + "/learn/self/F03.02");
  await page.getByText("Chọn hợp âm trong giọng").press("Enter");
  await expect(page.getByText("Bảng bảy bậc")).toHaveCount(0);
  await page.getByText("Nghe hợp âm", { exact: true }).press("Enter");
  await page.getByText("Bảng bảy bậc").click();
  await page.getByLabel("Nốt giữa").selectOption("65");
  await expect(page.locator(".fd [role=status]")).toContainText("Rê thứ");
  await page.screenshot({ path: info.outputPath("degree.png") });
  await page.locator(".fd nav").getByText("Nghe thử").click();
  await page.getByText("Nhấn và nghỉ", { exact: true }).first().click();
  await page.getByText(/6\/8 · 3/).click();
  await expect(page.locator(".fd output")).toContainText("Fa 65");
  const stage = page.locator(".fd");
  await stage.getByRole("button", { name: "Khoảng cách trên phím" }).click();
  await stage.getByText("Bốn xuống · 5").press("Enter");
  await expect(stage.locator("output")).toContainText(/Đô 60\s+Sol 55/);
  await stage.getByRole("button", { name: "Từ mô-típ tới hai phần" }).click();
  await stage.getByRole("button", { name: "Hỏi", exact: true }).click();
  await expect(stage.locator("output")).toContainText(/Sol 55\s+Đô 60\s+Mi 64/);
  await stage.getByRole("button", { name: "Cân và kiểm lại" }).click();
  await stage.getByText("Thêm trống").click();
  await expect(stage.locator("output")).toContainText(/Đô 60\s+Đô 60/);
  await page.screenshot({ path: info.outputPath("balance.png") });
});

test("Chords independently @pc", async ({ page, server }, info) => {
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.goto(server.url + "/learn/foundation/practice?skill=chord");
  const w = page.locator(".fd");
  await w.getByText("Nghe Âm chủ").click();
  await w.getByLabel("Gốc bậc ii").selectOption("9");
  await expect(w.getByText("Nghe Âm chủ ✓")).toBeVisible();
  for (const n of [57, 60, 64])
    await w
      .getByRole("button", { name: new RegExp("MIDI " + n + "$") })
      .press("Enter");
  await w.getByText("Khối tiếp theo").click();
  for (const n of [60, 64, 67])
    await w
      .getByRole("button", { name: new RegExp("MIDI " + n + "$") })
      .press("Enter");
  await w.getByText("Kiểm tra", { exact: true }).click();
  await expect(
    w.getByRole("status").filter({ hasText: /phím chung/ }),
  ).toBeVisible();
  await page.screenshot({ path: info.outputPath("chord.png") });
});

test("Journal remembers help and isolates profiles @pc", async ({
  page,
  server,
}) => {
  await page.goto(server.url + "/learn/foundation/practice?skill=scale");
  const w = page.locator(".fd");
  await w.getByText("Gợi ý 0/2").click();
  await expect(w.getByText("Đã xem gợi ý", { exact: true })).toBeVisible();
  await page.reload();
  await expect(w.getByText("Gợi ý 1/2")).toBeVisible();
  await w.getByText(/Sổ ·/).click();
  await w.getByLabel("Hồ sơ luyện").fill("Thứ hai");
  await w.getByText("Mở sổ này").click();
  await expect(w.getByText("Gợi ý 0/2")).toBeVisible();
  await w.getByText("Mình chưa nghe ra").click();
  await expect(w.locator('p[role="status"]')).toContainText(
    "Chưa kiểm phần nghe. Giữ nháp",
  );
});

test("16 bars draft export submit and return @pc", async ({
  page,
  server,
}, info) => {
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.goto(server.url + "/learn/foundation/piece");
  const w = page.locator(".fd");
  await w.getByLabel("Kick 1", { exact: true }).click();
  await w.getByLabel("Bass 1", { exact: true }).selectOption("1");
  await w.getByLabel("Giai điệu 1", { exact: true }).selectOption("3");
  await w.getByLabel("Hợp âm · bậc").selectOption("1");
  await w.getByText("Nhân 4 → 8 ô").click();
  await w.getByText("Nhân 8 → 16 ô").click();
  await w.getByLabel("Ô 16", { exact: true }).click();
  await w.getByLabel("Vỗ tay 4", { exact: true }).click();
  await w.getByLabel("Ô 9", { exact: true }).click();
  await w.getByRole("button", { name: "Lưu nháp", exact: true }).click();
  await expect(w.getByText(/Đã lưu nháp/)).toBeVisible();
  await page.reload();
  await expect(w.getByLabel("Ô 9", { exact: true })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await page.screenshot({ path: info.outputPath("piece.png") });
  await w.getByText("Nộp bài").click();
  await expect(w.getByText(/Ưu tiên · Chuyển hợp âm/)).toBeVisible();
  await w.getByRole("button", { name: "Lưới", exact: true }).click();
  await w.getByLabel("Hợp âm · bậc").selectOption("4");
  await w.getByText("Sửa và xuất", { exact: true }).click();
  await w.getByLabel(/Vì sao chuyển/).fill("Giữ Đô");
  await w.getByLabel("Ô đã sửa").selectOption("9");
  const download = page.waitForEvent("download");
  await w.getByText("Xuất WAV", { exact: true }).click();
  await w
    .getByLabel("Đo lại WAV trên máy")
    .setInputFiles(await (await download).path());
  await expect(w.getByText(/Khớp lưới/)).toBeVisible();
  await w.getByText("Nộp lại").click();
  await expect(w.getByText(/Ưu tiên · Tự sửa/)).toBeVisible();
  await expect(w.getByText(/Bản xuất · Chưa đủ/)).toBeVisible();
  await w.getByLabel("Phiên bản").selectOption("1");
  await expect(w.getByText(/Ưu tiên · Chuyển hợp âm/)).toBeVisible();
  await w.getByLabel("Phiên bản").selectOption("2");
  await w.getByText(/Ưu tiên · Tự sửa/).click();
  await expect(page).toHaveURL(/self\/F03.09/);
});

test("Blind location, wrong beat, stop and unsure @pc", async ({
  page,
  server,
}) => {
  test.setTimeout(60000);
  await page.goto(server.url + "/learn/foundation/practice?skill=ear&seed=1");
  const w = page.locator(".fd");
  await w.getByLabel("Ô nhịp").selectOption("2");
  await w.getByLabel("Phách").selectOption("3");
  await expect(w.getByText("Kiểm tra", { exact: true })).toBeDisabled();
  await w.getByText("Nghe A", { exact: true }).click();
  await expect(w.getByText("Nghe A ✓")).toBeVisible({ timeout: 15000 });
  await w.getByText("Nghe B", { exact: true }).click();
  await expect(w.getByText("Nghe B ✓")).toBeVisible({ timeout: 15000 });
  await w.getByText("Kiểm tra", { exact: true }).click();
  await expect(w.locator('[role="status"]')).toContainText("lệch phách");
  await w.getByLabel("Phách").selectOption("4");
  await w.getByText("Kiểm tra", { exact: true }).click();
  await expect(w.locator('[role="status"]')).toContainText("Đúng vị trí");
  await expect(w.getByText(/Đã sửa .*thử đề mới/).first()).toBeVisible();
  await page.reload();
  await expect(w.getByLabel("Phách")).toHaveValue("4");
  await w.getByText("Mình chưa nghe ra").click();
  await expect(w.locator('[role="status"]')).toContainText("Chưa kiểm");
  await page.evaluate(() =>
    window.addEventListener(
      "daw-audio-state",
      (e) =>
        (document.body.dataset.play = String((e as CustomEvent).detail.active)),
    ),
  );
  await w.getByText("Nghe A", { exact: true }).press("Enter");
  await expect(page.locator("body")).toHaveAttribute("data-play", "true");
  await w.getByText("Mục lục", { exact: true }).press("Enter");
  await expect(page.locator("body")).toHaveAttribute("data-play", "false");
});

test("Grid, interval, scale, repair and transfer @pc", async ({
  page,
  server,
}) => {
  test.setTimeout(60000);
  await page.goto(server.url + "/learn/foundation/practice?skill=grid");
  const w = page.locator(".fd");
  for (const i of [1, 1, 5, 12, 12])
    await w
      .getByRole("button", { name: new RegExp("^Bước " + i + " dài") })
      .press("Enter");
  const submit = async () => {
    await w.getByText("Kiểm tra", { exact: true }).click();
    await expect(w.locator('p[role="status"]')).toContainText("Khớp yêu cầu");
  };
  await w.getByText("Nghe Mẫu", { exact: true }).click();
  await submit();
  await w.locator("section").getByText("Tìm quãng", { exact: true }).click();
  await w.getByText("Nghe Gốc", { exact: true }).click();
  await w.getByLabel("Hướng", { exact: false }).first().selectOption("1");
  await w.getByLabel("Bán âm").selectOption("4");
  await w.getByLabel("Viết nốt đích").selectOption("8");
  await expect(w.getByText("Nghe Gốc ✓")).toBeVisible();
  await w.getByLabel(/MIDI 66$/).press("Enter");
  await submit();
  await w.locator("section").getByText("Dựng âm giai", { exact: true }).click();
  await w.getByText("Nghe Âm chủ", { exact: true }).click();
  for (const [i, n] of [2, 1, 2, 2, 1, 2, 2].entries())
    await w
      .getByLabel("Bước " + (i + 1), { exact: false })
      .selectOption(String(n));
  await submit();
  await w.locator("section").getByText("Tìm và sửa", { exact: true }).click();
  await w.getByText(/Nghe A · tìm lỗi/).click();
  await w.getByLabel("Vị trí sai").selectOption("3");
  await expect(w.getByText(/tìm lỗi ✓/)).toBeVisible();
  await w.getByLabel(/MIDI 59$/).press("Enter");
  await w.getByText("Nghe B của tôi").click();
  await submit();
  await w.getByText("Đề mới", { exact: true }).click();
  await expect(page).toHaveURL(/seed=2/);
  await expect(w.getByLabel("Vị trí sai")).toHaveValue("-9");
});

test("Learn foundation routes and keyboard @pc", async ({
  page,
  server,
}, info) => {
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.goto(server.url + "/learn");
  await page.getByRole("button", { name: "Bổ trợ" }).press("Enter");
  await expect(page.locator(".studyRouteStrip")).toBeVisible();
  await page.screenshot({ path: info.outputPath("map.png") });
  await page
    .locator(".studyRouteStrip")
    .getByText("Nền tảng", { exact: true })
    .press("Enter");
  await expect(page.getByText("Bước tiếp", { exact: true })).toBeVisible();
  await page.getByLabel(/Đã vẽ Pattern/).selectOption("SONG");
  await page.getByLabel(/Từ Mi lên Fa/).selectOption("2");
  await expect(page.getByText("Tìm bán âm trên phím đàn")).toBeVisible();
  await page.getByLabel(/Đã vẽ Pattern/).selectOption("PAT");
  await page.getByLabel(/Từ Mi lên Fa/).selectOption("1");
  await expect(page.getByText("Tập đưa Pattern vào Playlist")).toBeVisible();
});

test("Device failure keeps the learner choice pending @pc", async ({
  page,
  server,
}) => {
  await page.addInitScript(() => {
    Object.defineProperty(window, "AudioContext", {
      value: class {
        constructor() {
          throw new Error("No output");
        }
      },
    });
  });
  await page.goto(server.url + "/learn/foundation/practice?skill=ear");
  const w = page.locator(".fd");
  await w.getByLabel("Ô nhịp").selectOption("2");
  await w.getByLabel("Phách").selectOption("4");
  await w.getByText("Nghe A", { exact: true }).click();
  await expect(w.getByRole("alert")).toContainText("Chưa kiểm phần nghe");
  await expect(w.getByText("Kiểm tra", { exact: true })).toBeDisabled();
  await w.getByText("Mình chưa nghe ra").click();
  await expect(w.locator('p[role="status"]')).toContainText("Chưa kiểm");
  await page.reload();
  await expect(w.getByLabel("Phách")).toHaveValue("4");
  await expect(w.getByText("Chưa kiểm", { exact: true })).toBeVisible();
});

test("Four to sixteen, full listening and export @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(110000);
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto(server.url + "/learn/try");
  const beat = page.locator(".work16");
  await beat.getByLabel("Vỗ ở phách 4").press("Space");
  await beat.getByText("Giữ B", { exact: true }).click();
  await beat.getByLabel("Hồ sơ làm nhạc").fill("Nhịp thử");
  await beat.getByLabel("Tên dự án").fill("Tác phẩm");
  await beat.getByText("Mở hoặc tạo dự án").click();
  await beat.getByText("Lưu phiên bản").click();
  await expect(beat.getByRole("status")).toContainText("Đã lưu bản 1");
  await beat.getByText("Từ bốn ô tới bản nhạc 16 ô").click();
  const w = page.locator(".fd");
  await w.getByText("Lấy kick và clap từ Bốn ô nhịp").click();
  await expect(w.getByLabel("Kick 1", { exact: true })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await expect(w.getByLabel("Vỗ tay 4", { exact: true })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await w.getByLabel("Ô 4", { exact: true }).click();
  await expect(w.getByLabel("Vỗ tay 4", { exact: true })).toHaveAttribute(
    "aria-pressed",
    "false",
  );
  await w.getByLabel("Bass 1", { exact: true }).selectOption("1");
  await w.getByLabel("Giai điệu 1", { exact: true }).selectOption("3");
  await w.getByLabel("Hợp âm · bậc").selectOption("1");
  await w.getByLabel("BPM").selectOption("160");
  await expect(w.getByText(/160 BPM · Đô trưởng/)).toBeVisible();
  await expect(page.locator(".studioTelemetryBar")).toHaveCount(0);
  await w.getByText("Nhân 4 → 8 ô").click();
  await w.getByText("Nhân 8 → 16 ô").click();
  await w.getByRole("button", { name: "Lưu nháp", exact: true }).click();
  await expect(w.getByText(/Đã lưu nháp/)).toBeVisible();
  await page.goto(server.url + "/today");
  const resume = page.locator(".study10 a.action10");
  await expect(resume).toHaveAttribute("href","/learn/foundation/piece");
  await resume.press("Enter");
  await expect(w.getByLabel("Ô 9", { exact: true })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await expect(w.getByText(/160 BPM · Đô trưởng/)).toBeVisible();
  await w.getByLabel("Hợp âm · bậc").selectOption("4");
  await w.getByText("Sửa và xuất", { exact: true }).click();
  await w.getByLabel(/Vì sao chuyển/).fill("Thử giữ phím chung ở đầu phần sau");
  await w.getByLabel("Ô đã sửa").selectOption("9");
  await w
    .getByLabel(/So với A/)
    .fill("Thay nền ở ô 9 để kiểm điểm chuyển phần");
  const compare = w.getByText(/Tự kiểm A\/B/);
  await expect(compare).toBeDisabled();
  for (const key of ["1", "2"]) {
    await w.getByText("Dừng", { exact: true }).focus();
    await page.keyboard.press(key);
    const playing = w.getByText("Đang nghe " + (key === "1" ? "A" : "B"), {
      exact: true,
    });
    await expect(playing).toBeVisible();
    await expect(playing).not.toBeVisible({ timeout: 35000 });
  }
  await expect(compare).toBeEnabled();
  await compare.click();
  const download = page.waitForEvent("download");
  await w.getByText("Xuất WAV", { exact: true }).click();
  await w
    .getByLabel("Đo lại WAV trên máy")
    .setInputFiles(await (await download).path());
  await expect(w.getByText(/Khớp lưới/)).toBeVisible();
  await w.getByText(/Tự kiểm · đã nghe lại tệp/).click();
  await w.getByText("Nộp bài").click();
  await expect(w.getByText("Tiếp sang demo 60–90 giây")).toBeVisible();
  await expect(w.getByText(/Chưa có đánh giá của người nghe/)).toBeVisible();
  await page.screenshot({ path: info.outputPath("submitted.png") });
});

test("Self study passes the open book to practice and back @pc", async ({
  page,
  server,
}) => {
  await page.goto(server.url + "/learn/foundation/practice?skill=chord");
  const w = page.locator(".fd");
  await w.getByText(/Sổ ·/).click();
  await w.getByLabel("Hồ sơ luyện").fill("Sổ cũ");
  await w.getByText("Mở sổ này").click();
  await expect(w.getByText(/Sổ · Sổ cũ/)).toBeVisible();
  await page.goto(server.url + "/learn/self/F03.02");
  const ui = page.locator(".self");
  await ui.getByLabel("Hồ sơ làm nhạc").fill("Đàn");
  await ui.getByLabel("Tên dự án").fill("Vòng mới");
  await ui.getByRole("button", { name: "Mở sổ trên máy" }).click();
  await expect(ui.locator(".snav").first()).toContainText("Đàn / Vòng mới");
  await ui.getByRole("link", { name: "Luyện · Hợp âm" }).click();
  await expect(w.getByText(/Sổ · Đàn \/ Vòng mới/)).toBeVisible();
  await w.getByText("Gợi ý 0/2").click();
  await expect(w.getByText("Gợi ý 1/2")).toBeVisible();
  await w.getByText("Về bài · F03.02").click();
  await expect(ui.locator(".snav").first()).toContainText("Đàn / Vòng mới");
});

test("T02 challenge keeps assistance and hides the answer @pc",async({page,server}, info)=>{
 await page.goto(server.url+"/learn/foundation/practice?skill=grid&seed=1&mode=exam")
 const w=page.locator(".fd")
 await expect(w.getByText(/Đang kiểm tra/)).toBeVisible()
 await expect(w).not.toContainText("1 dài 2")
 await expect(w.getByLabel("Bước 1 dài 0",{exact:true})).toHaveAttribute("aria-pressed","false")
 await page.screenshot({path:info.outputPath("exam.png")})
 await w.getByText("Gợi ý 0/2").click()
 await expect(w.getByText(/Luyện có hỗ trợ/)).toBeVisible()
 await page.reload()
 await expect(w.getByText(/Luyện có hỗ trợ/)).toBeVisible()
 await w.getByText("Gợi ý 1/2").click()
 await expect(w).toContainText("1 dài 2")
 await w.getByText("Đề mới",{exact:true}).click()
 await expect(w.getByText(/Đang kiểm tra/)).toBeVisible()
 await expect(w).not.toContainText("1 dài 2")
})
