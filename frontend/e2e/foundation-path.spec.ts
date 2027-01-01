import { test } from "./server";
import { expect } from "@playwright/test";
test("Path core and extensions @pc", async ({ page, server }, info) => {
  await page.goto(server.url + "/today");
  await page.getByText("Nhạc lý từ đầu · 6 chặng").press("Enter");
  const w = page.locator(".fd");
  await w.getByText("Swing", { exact: true }).click();
  await w.getByText("Cú vỗ giữa phách").click();
  await expect(
    w.getByRole("status").filter({ hasText: "Đúng." }),
  ).toBeVisible();
  await w.getByText(/Mở rộng sau/).click();
  await w.getByText("Hợp âm bảy", { exact: true }).click();
  await w.getByText("Cm7", { exact: true }).press("Enter");
  await expect(w.locator("output")).toContainText("Mi♭ 63");
  await page.screenshot({ path: info.outputPath("path.png") });
});

test("Voicing transfer and undo @pc", async ({ page, server }, info) => {
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.goto(server.url + "/learn/self/F03.02");
  await page.getByText("Phòng phím", { exact: true }).press("Enter");
  const w = page.locator(".fd");
  await w.getByText("Giữ A", { exact: true }).click();
  await w.getByLabel("Thế đảo").selectOption("1");
  await expect(w.locator("output")).toContainText("Fa F 53");
  await w.getByText("Hoàn tác").click();
  await expect(w.locator("output")).toContainText("Rê D 50");
  await w.getByText("Làm lại").click();
  await page.evaluate(() =>
    window.addEventListener("daw-audio-state", (e) => {
      document.body.dataset.play = String((e as CustomEvent).detail.active);
    }),
  );
  await page.keyboard.press("2");
  await expect(page.locator("body")).toHaveAttribute("data-play", "true");
  await page.keyboard.press("Escape");
  await expect(page.locator("body")).toHaveAttribute("data-play", "false");
  await page.screenshot({ path: info.outputPath("lab.png") });
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.screenshot({ path: info.outputPath("lab-large.png") });
  await w.getByText(/Chọn ô nhận/).click();
  await w.getByText("Đặt vào ô này").click();
  await expect(w.getByText(/Đoạn giữ nguyên/)).toContainText(
    "Rê MIDI 62 · phách 1 · xung 0",
  );
  await w.getByRole("button", { name: "Lưu nháp", exact: true }).click();
  await expect(w.getByText(/Đã lưu nháp/)).toBeVisible();
  await page.reload();
  await expect(w.getByText(/Đoạn giữ nguyên/)).toContainText(
    "Rê MIDI 62 · phách 1 · xung 0",
  );
});

test("Bank key scale and independent interval @pc", async ({
  page,
  server,
}, info) => {
  await page.goto(
    server.url + "/learn/foundation/practice?skill=scale&seed=2000",
  );
  const w = page.locator(".fd");
  await w.getByText("Nghe Âm chủ").click();
  await expect(w.getByText("Nghe Âm chủ ✓")).toBeVisible();
  for (const n of [64, 66, 68, 69, 71, 73, 75, 76])
    await w.getByLabel(new RegExp("MIDI " + n + "$")).press("Enter");
  await w.getByText("Kiểm tra", { exact: true }).click();
  await expect(w.locator("p[role=status]")).toContainText("Khớp");
  await expect(w.locator("output")).toContainText("Rê♯ 75");
  await page.screenshot({ path: info.outputPath("scale.png") });
  await w.getByText("Vào kiểm tra", { exact: true }).click();
  await expect(w.locator("output")).toHaveText("");
  await expect(w.locator("p[role=status]")).toHaveCount(0);
  await w.getByLabel("Mức thử").selectOption("3000");
  await expect(w.getByText("Âm giai nào vừa đi lên?")).toBeVisible();
});

test("Hearing interrupted and completed @pc", async ({
  page,
  server,
}, info) => {
  await page.goto(server.url + "/today");
  await page.getByText("Luyện tai nhanh", { exact: true }).click();
  const w = page.locator(".fd");
  await w.getByLabel("Trọng tâm nghe").selectOption("3");
  await w.getByText("Nghe chậm", { exact: true }).click();
  await w.getByText("Nghe A", { exact: true }).click();
  await w.getByText("Dừng", { exact: true }).click();
  await w.getByText("A", { exact: true }).click();
  const submit = w.getByText("Kiểm tra", { exact: true });
  await expect(submit).toBeDisabled();
  for (const c of ["A", "B"]) {
    await w.getByText("Nghe " + c, { exact: true }).click();
    await expect(w.getByText("Nghe " + c + " ✓")).toBeVisible();
  }
  await submit.click();
  await w.getByText("Nốt ba A").click();
  await expect(w.getByText(/cách gốc ba bán âm/).first()).toBeVisible();
  await page.screenshot({ path: info.outputPath("ears.png") });
  await w.getByText("Đề mới", { exact: true }).click();
  await expect(submit).toBeDisabled();
});

test("Compose transfer subdivisions, bass and restore @pc", async ({
  page,
  server,
}, info) => {
  await page.goto(server.url + "/learn/foundation/practice?skill=grid");
  const w = page.locator(".fd");
  await w.getByLabel("Bước 4 dài 0", { exact: true }).click();
  await w.getByText(/Chọn ô nhận/).click();
  await w.getByText("Đặt vào ô này").click();
  await expect(w.getByText(/Đoạn giữ nguyên/)).toContainText(
    "Vỗ MIDI 39 · phách 1 · xung 360",
  );
  await w.getByText("Hoàn tác", { exact: true }).click();
  await expect(w.getByText(/Đoạn giữ nguyên/)).toHaveCount(0);
  await w.getByText("Đặt vào ô này").click();
  await w.getByLabel("Hợp âm · bậc").selectOption("1");
  await w.getByLabel("Kick 1", { exact: true }).click();
  await w.getByText("Viết câu", { exact: true }).click();
  await w.getByLabel("Thế đảo nền").selectOption("1");
  await w.getByText(/Thay bass/).click();
  await expect(w.getByText(/cùng vào trên lưới ở phách 1/)).toBeVisible();
  await w.getByText("Kick + bass").click();
  await page.screenshot({ path: info.outputPath("compose.png") });
  await w.getByRole("button", { name: "Lưu nháp", exact: true }).click();
  await expect(w.getByText(/Đã lưu nháp/)).toBeVisible();
  await page.reload();
  await expect(w.getByText(/Đoạn giữ nguyên/)).toContainText(
    "Vỗ MIDI 39 · phách 1 · xung 360",
  );
  await w.getByText("Viết câu", { exact: true }).click();
  await expect(w.getByLabel("Thế đảo nền")).toHaveValue("1");
});

test("Milestones resume correct revision after remedial lesson @pc", async ({
  page,
  server,
}, info) => {
  await page.goto(server.url + "/learn/foundation/piece");
  const w = page.locator(".fd");
  await w.getByLabel("Kick 1", { exact: true }).click();
  await w.getByText("Mốc dự án", { exact: true }).click();
  await w
    .getByLabel(/Quyết định của tôi/)
    .fill("Giữ phách đầu khi bỏ tiếng vỗ");
  await w.getByRole("button", { name: "Lưu nháp", exact: true }).click();
  await expect(w.getByText(/Đã lưu nháp/)).toBeVisible();
  await page.screenshot({ path: info.outputPath("milestones.png") });
  await w.getByText(/Bài bù · ô 2/).press("Enter");
  await page.getByText("Về ô đang sửa · bản 1").press("Enter");
  await expect(w.getByText("Làm ở ô 2")).toBeVisible();
  await expect(w.getByLabel(/Quyết định của tôi/)).toHaveValue(
    "Giữ phách đầu khi bỏ tiếng vỗ",
  );
});
test("Competing tabs reject stale revision and WAV @pc", async ({
  page,
  server,
}) => {
  const url = server.url + "/learn/foundation/piece";
  await page.goto(url);
  const another = await page.context().newPage();
  await another.goto(url);
  const second = another.locator(".fd");
  await second.getByLabel("Vỗ tay 2").click();
  const w = page.locator(".fd");
  await w.getByLabel("Kick 1", { exact: true }).click();
  await w.getByRole("button", { name: "Lưu nháp", exact: true }).click();
  await expect(w.getByText(/Đã lưu nháp/)).toBeVisible();
  await second.getByRole("button", { name: "Lưu nháp", exact: true }).click();
  await expect(second.getByRole("alert")).toContainText("Chưa lưu");
  await expect(second.getByLabel("Vỗ tay 2")).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await another.close();
  await w.getByText("Sửa và xuất", { exact: true }).click();
  const download = async () => {
    const pending = page.waitForEvent("download");
    await w.getByText("Xuất WAV").click();
    return (await pending).path();
  };
  const old = await download();
  const input = w.getByLabel(/Đo lại WAV/);
  await input.setInputFiles(old);
  await expect(w.getByText(/Khớp lưới/)).toBeVisible();
  await w.getByText("Lưới", { exact: true }).click();
  await w.getByLabel("Kick 2", { exact: true }).click();
  await w.getByText("Sửa và xuất", { exact: true }).click();
  await expect(w.getByText(/Khớp lưới/)).toHaveCount(0);
  await input.setInputFiles(old);
  await expect(w.getByText(/Tệp khác bản web/)).toBeVisible();
  await input.setInputFiles(await download());
  await expect(w.getByText(/Khớp lưới/)).toBeVisible();
});

test("Repair edit invalidates the previous playback @pc", async ({
  page,
  server,
}) => {
  await page.goto(server.url + "/learn/foundation/practice?skill=repair");
  const w = page.locator(".fd");
  const b = w.getByText("Nghe B của tôi");
  await w.getByLabel("Vị trí sai").selectOption("3");
  await w.getByLabel(/MIDI 59$/).press("Enter");
  await expect(b).toBeDisabled();
  await w.getByText(/Nghe A · tìm lỗi/).click();
  await expect(b).toBeEnabled();
  await b.click();
  const check = w.getByText("Kiểm tra", { exact: true });
  await expect(check).toBeEnabled();
  await w.getByLabel(/MIDI 60$/).press("Enter");
  await expect(check).toBeDisabled();
  await w.getByLabel(/MIDI 59$/).press("Enter");
  await expect(check).toBeDisabled();
  await b.click();
  await expect(check).toBeEnabled();
});

test("T01 offline grid to exported WAV and T02 assisted correction @pc", async ({
  page,
  server,
}, info) => {
  const denied: string[] = [];
  await page.route("**/*", (r) => {
    const url = new URL(r.request().url());
    if (
      url.origin !== server.url ||
      /gemini|ollama|embedding|\/coach\//i.test(url.pathname)
    ) {
      denied.push(url.pathname);
      return r.abort();
    }
    return r.continue();
  });
  await page.goto(
    server.url + "/learn/foundation/practice?skill=grid&mode=exam&seed=1",
  );
  const w = page.locator(".fd");
  await w.getByText("Gợi ý 0/2").click();
  await w.getByText("Gợi ý 1/2").click();
  await expect(w).toContainText("12 dài 2");
  await page.reload();
  await expect(w.getByText("Gợi ý 2/2")).toBeVisible();
  for (const n of [1, 1, 5, 12, 12])
    await w
      .getByRole("button", { name: new RegExp("^Bước " + n + " dài") })
      .press("Enter");
  await w.getByText("Nghe Mẫu", { exact: true }).click();
  await w.getByText("Kiểm tra", { exact: true }).click();
  await expect(w.locator("p[role=status]")).toContainText("Khớp");
  await expect(w.getByText(/Đã sửa .*thử đề mới/).first()).toBeVisible();
  await w.getByText(/Chọn ô nhận/).click();
  await w.getByText("Đặt vào ô này").click();
  await w.getByText("Lưu nháp", { exact: true }).click();
  await expect(w.getByText(/Đã lưu nháp/)).toBeVisible();
  await page.reload();
  await expect(w.getByText(/Đoạn giữ nguyên/)).toContainText(
    "Vỗ MIDI 39 · phách 3 · xung 1320",
  );
  await w.getByText("Nghe ô", { exact: true }).click();
  await w.getByText("Sửa và xuất", { exact: true }).click();
  const download = page.waitForEvent("download");
  await w.getByText("Xuất WAV", { exact: true }).click();
  await w.getByLabel(/Đo lại WAV/).setInputFiles(await (await download).path());
  await expect(w.getByText(/Khớp lưới/)).toBeVisible();
  expect(denied).toEqual([]);
  await page.screenshot({ path: info.outputPath("offline.png") });
});

test("Calm Studio PC layout, feedback and keyboard focus @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(90000);
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (msg) => {
    if (msg.type() === "error") errors.push(msg.text());
  });
  await page.emulateMedia({ reducedMotion: "reduce" });
  for (const route of [
    "path",
    "keys",
    "practice?skill=grid&mode=exam",
    "practice?skill=ear&seed=4000",
    "piece",
  ]) {
    await page.goto(server.url + "/learn/foundation/" + route);
    const stage = page.locator(".fd-stage");
    await expect(stage.locator("aside")).toBeVisible();
    await page.evaluate(() => document.fonts.ready);
    if (route === "path") {
      await stage.getByText("Cả trống trầm", { exact: true }).press("Enter");
      const response = stage.locator("p[role=status]");
      await expect(response).toHaveAttribute("data-passed", "false");
      const correct = stage.getByText("Cú vỗ giữa phách", { exact: true });
      await correct.press("Enter");
      await expect(response).toHaveAttribute("data-passed", "true");
      await expect(correct).toBeFocused();
      await expect(correct).toHaveCSS("outline-style", "solid");
    }
    if (route === "piece") {
      await expect(stage.getByText("Lưu nháp để so A/B")).toBeVisible();
      await expect(stage.getByText("A đã lưu · B đang sửa")).toHaveCount(0);
    }
    for (const [width, height] of [
      [1280, 720],
      [1440, 900],
    ]) {
      await page.setViewportSize({ width, height });
      const bounds = await stage.evaluate((el) => {
        const doc = document.documentElement;
        const dock = el.querySelector("aside")!;
        return {
          outerWidth: doc.scrollWidth - doc.clientWidth,
          outerHeight: doc.scrollHeight - doc.clientHeight,
          stageOverflow: el.scrollWidth - el.clientWidth,
          stageBottom: el.getBoundingClientRect().bottom,
          dock: dock.getBoundingClientRect().width,
          nested: dock.scrollHeight - dock.clientHeight,
          primary: el.querySelectorAll(".fd-primary").length,
        };
      });
      const label = route + " · " + width;
      await page.screenshot({
        path: info.outputPath(
          route.replace(/[^a-z0-9]/gi, "-") + "-" + width + ".png",
        ),
      });
      expect(bounds.outerWidth, label).toBe(0);
      expect(bounds.outerHeight, label).toBe(0);
      expect(bounds.stageOverflow, label).toBe(0);
      expect(bounds.stageBottom, label).toBeLessThanOrEqual(height);
      expect(bounds.nested, label).toBeLessThanOrEqual(1);
      expect(bounds.dock, label).toBeGreaterThanOrEqual(320);
      expect(bounds.dock, label).toBeLessThanOrEqual(340);
      expect(bounds.primary, label).toBeLessThanOrEqual(1);
    }
  }
  expect(errors).toEqual([]);
});
