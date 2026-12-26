import { test } from "./server";
import { expect, type Page } from "@playwright/test";
import { fixture } from "./coach-flow";

async function openBook(page: Page) {
  const ui = page.locator(".self");
  await ui.getByLabel("Hồ sơ làm nhạc").fill("pc");
  await ui.getByLabel("Tên dự án").fill("bài thử");
  await ui.getByRole("button", { name: "Mở sổ trên máy" }).click();
  await expect(ui.getByText("Đổi sổ ở mục lục")).toBeVisible();
  if(!page.url().endsWith("/learn/self"))await ui.getByRole("button",{name:"Sổ đầy đủ"}).click();
  return ui;
}

test("Independent · diagnosis, 14 styles, discard, saved help, offline rollback @pc", async ({
  page,
  server,
}) => {
  test.setTimeout(65000);
  await page.goto(server.url + "/learn/self");
  const ui = await openBook(page);
  await ui.getByText("Kiểm tra trình độ").click();
  await ui
    .getByRole("link", { name: "Vì sao bass và kick chưa ăn nhau?" })
    .click();
  await ui.getByRole("button",{name:"Sổ đầy đủ"}).click();
  await ui.getByText("Gợi ý mức 1").click();
  await expect(ui.getByText(/Đã dùng 1/)).toBeVisible();
  await ui.getByLabel(/Mốc nghe ·/).fill("sẽ hủy");
  await ui.getByRole("link", { name: "Tự làm nhạc", exact: true }).click();
  await ui.getByText("Ở lại", { exact: true }).click();
  await ui.getByText("Hủy sửa", { exact: true }).click();
  await expect(ui.getByLabel(/Mốc nghe ·/)).toHaveValue("");
  await page.reload();
  await openBook(page);
  await expect(ui.getByText(/Đã dùng 1/)).toBeVisible();
  await ui.getByLabel(/Mốc nghe ·/).fill("ô 4");
  await ui.getByLabel("WAV A", { exact: true }).setInputFiles(fixture(false));
  await expect(ui.getByText(/A · 8.00 s/)).toBeVisible();
  await page.route("**/self/save", (r) => r.abort(), { times: 1 });
  await ui.getByText("Lưu nháp", { exact: true }).click();
  await expect(ui.getByRole("status")).toContainText("Chưa lưu");
  await expect(ui.getByText(/A · 8.00 s/)).toBeVisible();
  await ui.getByText("Lưu nháp", { exact: true }).click();
  await expect(ui.getByRole("status")).toContainText("đã lưu");
  await ui.getByRole("link", { name: "Tự làm nhạc", exact: true }).click();
  const options = ui.getByRole("combobox", { name: "Thể loại" });
  await expect(options.locator("option")).toHaveCount(15);
  const names = await options.locator("option").allTextContents();
  expect(names.length).toBe(15);
  for (const style of names.slice(1)) {
    await options.selectOption({ label: style });
    await expect(ui.locator('details[open] a[href*="?style="]')).toHaveCount(3);
  }
  await ui.getByRole("link", { name: /A08.10 ·/ }).click();
  await expect(ui.getByText(/Đặt một chất liệu tự viết/)).toBeVisible();
  await ui.getByRole("button",{name:"Thực hành",exact:true}).click();
  await expect(ui.getByText("Gợi ý mức 1")).toBeVisible();
});

test("Independent · blank to portfolio revision with changed delivery @pc", async ({
  page,
  server,
}, info) => {
  await page.goto(server.url + "/learn/self/Z01.02");
  const ui = await openBook(page);
  await ui.getByLabel(/Kiểm thư mục ·/).fill("Trống, chưa đặt clip");
  await ui.getByLabel(/Sản phẩm · tên/).fill("Buoi1-v01");
  await ui.getByText("Lưu nháp", { exact: true }).click();
  await expect(ui.getByRole("status")).toContainText("đã lưu");
  await page.goto(server.url + "/learn/self/R05.10");
  await openBook(page);
  await ui.getByLabel(/Mốc nghe ·/).fill("đầu, giữa và cuối");
  await ui.getByLabel(/Sản phẩm · tên/).fill("EP thử nghiệm luồng");
  await expect(ui.getByText("Thay đổi mô phỏng sau bản đầu")).toHaveCount(0);
  await ui.getByLabel(/Người nghe, chủ đề/).fill("QA · kiểm gói thử");
  await ui
    .getByLabel(/Thứ tự bản đầu/)
    .fill("QA · ba bài lần lượt mở, phát triển, kết");
  await ui.getByText("Nộp bản này", { exact: true }).click();
  await expect(ui.getByText("Thay đổi mô phỏng sau bản đầu")).toBeVisible();
  for (let i = 0; i < 3; i++) {
    await ui.getByText(i + 1 + " · Ghi sản phẩm").click();
    await ui
      .getByLabel("Tên và mục đích")
      .nth(i)
      .fill("thử " + i);
    await ui
      .getByLabel(/Nguồn, quyền/)
      .nth(i)
      .fill("tự làm");
    await ui
      .getByLabel(/Bản đầu ·/)
      .nth(i)
      .fill("v01");
    await ui
      .getByLabel(/Mã dự án gốc/)
      .nth(i)
      .fill("QA-" + i);
    await ui
      .getByLabel(/Đường dẫn tương đối/)
      .nth(i)
      .fill("ep/" + i + ".wav");
    await ui
      .getByLabel(/Vai trò, phiên bản/)
      .nth(i)
      .fill("QA · diễn tập phục hồi");
    await ui.getByLabel("Nguồn phản hồi").nth(i).selectOption("scenario");
    await ui
      .getByLabel(/Nhận xét, sửa/)
      .nth(i)
      .fill("đổi thứ tự để bớt đột ngột");
    await ui
      .getByLabel("Tên tệp bản cuối")
      .nth(i)
      .fill("bài " + i + ".wav");
    await ui
      .getByLabel(/Mốc nghe khi mở lại/)
      .nth(i)
      .fill("thử lưu quy trình, chưa kiểm DAW");
  }
  await ui.getByLabel(/Danh mục tệp/).fill("bảng kê thử và bản không giọng");
  await ui.getByRole("combobox", { name: "Quyết định" }).selectOption("own");
  await ui.getByLabel(/Lý do chọn/).fill("đổi chỗ để mạch nghe dễ theo");
  await ui.getByLabel(/Phép thử loại/).fill("nghe lại hai đầu");
  await ui.getByLabel("Độ chắc chắn").selectOption({ index: 1 });
  await ui.getByText("Đối chiếu 4 tiêu chí riêng").click();
  for (const s of await ui
    .locator("details")
    .filter({ hasText: "Đối chiếu 4 tiêu chí riêng" })
    .locator("select")
    .all())
    await s.selectOption("1");
  await ui.getByText("Lưu tự kiểm", { exact: true }).click();
  await expect(ui.getByRole("status")).toContainText("Đã tự kiểm");
  await ui.getByText("Làm đề mới", { exact: true }).click();
  await expect(ui.getByText("Tên tệp bản cuối")).toHaveCount(0);
  await ui.getByText("Hủy sửa", { exact: true }).click();
  await ui.getByRole("link", { name: "Tự làm nhạc", exact: true }).click();
  await ui.getByText(/Hồ sơ sản phẩm và lịch ôn/).click();
  await expect(ui.getByText(/Cấp 5 · thử 0/)).toBeVisible();
  await page.screenshot({ path: info.outputPath("ep.png") });
});

test("Independent · late response and cancel selected bar @pc", async ({
  page,
  server,
}) => {
  await page.goto(server.url + "/learn/song?style=trap");
  await page.getByLabel("Hồ sơ làm nhạc").fill("pc");
  await page.getByLabel("Tên bài").fill("timing");
  await page.getByLabel("Dùng Trap cho bài mới").check();
  await page.getByRole("button", { name: "Tạo hoặc mở bài" }).click();
  const ui = page.locator(".studies");
  await ui.locator("summary").click();
  await ui.getByLabel(/Tôi chọn mục tiêu/).check();
  const [a, b] = await ui
    .locator("a[download]")
    .first()
    .waitFor()
    .then(() =>
      ui
        .locator("a[download]")
        .evaluateAll((nodes) =>
          nodes.map((n) => (n as HTMLAnchorElement).href.split(",")[1]),
        ),
    );
  const file = (data: string) => ({
    name: "submission.mid",
    mimeType: "audio/midi",
    buffer: Buffer.from(data, "base64"),
  });
  await ui.getByLabel("Bản MIDI A").setInputFiles(file(a));
  const bar = (i: number) =>
    ui.getByRole("button", { name: new RegExp("^Ô " + i + " ·") });
  await bar(3).click();
  await ui.getByText("Tại sao?", { exact: true }).click();
  await expect(ui.getByText(/Tại ô 3/)).toBeVisible();
  for (const action of ["đổi", "hủy"]) {
    let release!: () => void;
    const gate = new Promise<void>((resolve) => {
      release = resolve;
    });
    let received!: () => void;
    const request = new Promise<void>((resolve) => {
      received = resolve;
    });
    await page.route(
      "**/studies/hats?*selected=*",
      async (route) => {
        const real = await route.fetch();
        received();
        await gate;
        await route.fulfill({ response: real }).catch(() => {});
      },
      { times: 1 },
    );
    await bar(2).click();
    await ui.getByText("Vì sao ở đây?", { exact: true }).click();
    await request;
    if (action === "đổi") await bar(1).click();
    else await ui.getByText("Hủy", { exact: true }).click();
    release();
    await bar(3).click();
    await ui.getByText("Tại sao?", { exact: true }).click();
    await expect(ui.getByText(/Tại ô 3/)).toBeVisible();
    await expect(ui.getByText(/Tại ô 2/)).toHaveCount(0);
  }
  await ui.getByLabel("Bản MIDI B").setInputFiles(file(b));
  await expect(ui.getByText(/Đã khớp bài này/)).toBeVisible();
  await expect(ui.getByText(/Tại ô 3/)).toHaveCount(0);
  await bar(3).click();
  await ui.getByText("Vì sao ở đây?", { exact: true }).click();
  await expect(ui.getByText(/Tại ô 3/)).toBeVisible();
});

if (process.env.DAW_FACTORY_RENDER && process.env.DAW_FACTORY_SILENT) {
  test("Independent · real FL renders distinguish silent from signal @pc", async ({
    page,
    server,
  }) => {
    const { join } = await import("node:path");
    await page.goto(server.url + "/learn/self/Z01.08");
    const ui = await openBook(page);
    await ui.getByLabel(/Mốc nghe ·/).fill("đầu tệp");
    await ui.getByLabel(/Sản phẩm · tên/).fill("Kiểm WAV đã xuất trước đây");
    await ui
      .getByLabel(/Chặng cuối còn tín hiệu/)
      .fill("Đối chiếu tệp với cột mức.");
    for (const [folder, silent] of [
      [process.env.DAW_FACTORY_SILENT!, true],
      [process.env.DAW_FACTORY_RENDER!, false],
    ] as const) {
      const measured = page.waitForResponse((r) =>
        r.url().includes("/self/wave?slot=A"),
      );
      await ui
        .getByLabel("WAV A", { exact: true })
        .setInputFiles(join(folder, "flkeys.wav"));
      expect((await measured).ok()).toBeTruthy();
      await expect(
        ui.getByText(silent ? /A · .*im lặng/ : /A · .*đỉnh mẫu/),
      ).toBeVisible();
      const { readFile } = await import("node:fs/promises");
      const proof = await (
        await page.request.post(server.url + "/api/v1/self/wave?slot=A", {
          headers: { "x-classroom": "1" },
          data: await readFile(join(folder, "flkeys.wav")),
        })
      ).json();
      expect(proof.peak === 0).toBe(silent);
      const submit = ui.getByText("Nộp bản này", { exact: true });
      if (silent) await expect(submit).toBeDisabled();
      else await expect(submit).toBeEnabled();
    }
  });
}
