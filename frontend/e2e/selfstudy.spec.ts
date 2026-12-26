import { test } from "./server";
import { expect } from "@playwright/test";
import { fixture } from "./coach-flow";

for (const [unit, width, height] of [
  ["Z01.08", 1366, 768],
  ["P02.06", 1920, 1080],
  ["A01.10", 1093, 614],
] as const) {
  test(
    "Self study offline " + unit + " @pc",
    async ({ page, server }, info) => {
      test.setTimeout(45000);
      page.setDefaultTimeout(6000);
      const denied: string[] = [];
      await page.route("**/*", (r) => {
        const url = new URL(r.request().url());
        if (
          url.origin !== server.url ||
          /ollama|generate|embedding|mix-coach|11434/.test(url.href)
        ) {
          denied.push(url.href);
          return r.abort();
        }
        return r.continue();
      });
      await page.setViewportSize({ width, height });
      const ui = page.locator(".self");
      const click = (name: string) =>
        ui.getByRole("button", { name, exact: true }).click();
      if (unit === "Z01.08") {
        await page.goto(server.url + "/today");
        await page.locator(".continueSelf").click();
        await expect(ui.getByText("Tôi chưa từng dùng DAW")).toHaveAttribute(
          "href",
          "/learn/self/Z01.01",
        );
        await ui.getByLabel("Tìm theo mục tiêu").fill(unit);
        await ui.getByRole("link", { name: /^Z01[.]08 ·/ }).click();
      } else await page.goto(server.url + "/learn/self/" + unit);
      await ui.getByLabel("Hồ sơ làm nhạc").fill("Thử");
      await ui.getByLabel("Tên dự án").fill("Riêng");
      await click("Mở sổ trên máy");
      await click("Sổ đầy đủ");
      await expect(ui.getByText("Đổi sổ ở mục lục")).toBeVisible();
      await expect(ui.getByText(/Ollama|Dùng AI/)).toHaveCount(0);
      if (unit === "Z01.08")
        await ui.getByLabel("Bạn thấy gì").selectOption({ index: 1 });
      await click("Gợi ý mức 1");
      await ui.getByLabel(/Mốc nghe|Hai mốc/).fill("0:02 và 0:04");
      await ui.getByLabel(/Sản phẩm · tên/).fill("Dự án thử 01");
      await ui
        .getByLabel("WAV A", { exact: true })
        .setInputFiles(fixture(false));
      await expect(ui.getByText(/A · 8.00 s/)).toBeVisible();
      await ui.getByLabel("WAV A", { exact: true }).setInputFiles({
        name: "bad.wav",
        mimeType: "audio/wav",
        buffer: Buffer.from("bad"),
      });
      await expect(ui.getByRole("alert")).toContainText("bản trước");
      if (unit !== "Z01.08") {
        await ui
          .getByLabel("WAV B", { exact: true })
          .setInputFiles(fixture(true));
        await expect(ui.getByText(/B · 8.00 s/)).toBeVisible();
        await click("So cùng mốc · A");
        await click("So cùng mốc · B");
        await click("Ghi mốc đang nghe");
        await expect(ui.getByLabel(/Mốc nghe|Hai mốc/)).toHaveValue(/Nghe B/);
        await click("Dừng nghe");
      }
      if (unit === "Z01.08") {
        await expect(
          ui.getByText("Nộp bản này", { exact: true }),
        ).toBeDisabled();
        await ui
          .getByLabel(/Chặng cuối còn tín hiệu/)
          .fill(
            "Kênh nguồn im khi vạch ở ngoài clip. Đặt vạch trước clip thì tổng nhảy.",
          );
      }
      if (unit === "P02.06") {
        await ui
          .getByLabel(/Dự đoán trước khi đo và khác/)
          .fill("QA · một cú mờ khi ghép");
        await ui
          .getByLabel(/Biến duy nhất/)
          .fill("QA · rút đuôi ở vùng xuất cũ");
      }
      if (unit === "A01.10") {
        await ui
          .getByLabel(/Cách giữ cùng lead/)
          .fill("QA · cố định lead và tempo");
        await ui
          .getByLabel(/Điểm đến của nốt/)
          .fill("QA · so điểm căng và chữ ở mono");
        await expect(ui.getByText(/Đoạn điệp khúc cần mở hơn/)).toHaveCount(0);
      }
      await click("Nộp bản này");
      await expect(ui.getByRole("status")).toContainText("Đã nộp");
      if (unit === "A01.10") {
        await ui
          .getByLabel(/Hai cách sửa/)
          .fill("Bỏ lớp hoặc đổi âm vực. Bỏ lớp nghe mỏng hơn.");
        const wav = fixture(true);
        wav.buffer.writeInt16LE(10, 44);
        await ui.getByLabel("WAV C", { exact: true }).setInputFiles(wav);
        await expect(ui.getByText(/C · 8.00 s/)).toBeVisible();
      }
      await ui.getByRole("combobox", { name: /Quyết định/ }).selectOption("A");
      await ui
        .getByLabel(/Đường tín hiệu bạn|Lý do chọn/)
        .fill("Giữ A nghe rõ ở đầu");
      await ui.getByLabel(/Bước sửa|Phép thử loại/).fill("Đã so lại trước sau");
      await ui.getByLabel("Độ chắc chắn").selectOption({ index: 1 });
      await ui
        .getByText(
          unit === "Z01.08"
            ? "Đối chiếu 2 tiêu chí riêng"
            : "Đối chiếu 3 tiêu chí riêng",
        )
        .click();
      for (const s of await ui.locator("details select").all())
        await s.selectOption("1");
      await click("Lưu tự kiểm");
      await expect(ui.getByRole("status")).toContainText("Đã tự kiểm");
      await server.restart();
      await page.goto(server.url + "/today");
      await page.locator(".continueSelf").click();
      await expect(ui.getByText("Đổi sổ ở mục lục")).toBeVisible();
      await click("Sổ đầy đủ");
      await expect(ui.getByText(/Chọn lại WAV trên máy/)).toBeVisible();
      await expect(ui.getByText("Đã dùng 1/3", { exact: false })).toBeVisible();
      await expect(ui.locator("audio")).toHaveCount(0);
      await click("Làm đề mới");
      await expect(ui.getByText(/Đã dùng 0/)).toBeVisible();
      await expect(ui.locator(".brief")).toContainText("Đề mới");
      await expect(ui.getByLabel(/Mốc nghe|Hai mốc/)).toHaveValue("");
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBeTruthy();
      await page.screenshot({ path: info.outputPath(unit + ".png") });
      expect(denied).toEqual([]);
    },
  );
}
test("Self study every unit via index and keyboard @pc", async ({
  page,
  server,
}, info) => {
  test.setTimeout(300000);
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto(server.url + "/learn/self");
  const units = await (
    await page.request.get(server.url + "/api/v1/self/units")
  ).json();
  const ui = page.locator(".self");
  for (const x of units) {
    const link = ui
      .locator('a[href="/learn/self/' + x.id + '"]')
      .filter({ hasText: x.id })
      .first();
    const d = link.locator("xpath=ancestor::details[1]");
    // A restored group is already expanded. Verify the keyboard target both
    // when opening a new group and when resuming within the previous one.
    if (!(await d.evaluate(element => (element as HTMLDetailsElement).open))) {
      await d.locator("summary").first().click();
    }
    await expect(link).toBeVisible();
    await link.press("Enter");
    await expect(ui.getByRole("heading", { level: 1 })).toHaveText(x.goal);
    await expect(ui.locator(".brief")).toContainText(x.listen);
    if (x.id.endsWith(".10"))
      await page.screenshot({
        path: info.outputPath("module-" + x.id + ".png"),
      });
    await ui.getByRole("link", { name: "Tự làm nhạc", exact: true }).click();
    await expect(link).toBeFocused();
  }
  console.log("Đã mở", units.length);
});
