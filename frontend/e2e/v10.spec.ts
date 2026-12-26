import { test } from "./server";
import { expect, type Page } from "@playwright/test";

async function draft(page: Page, url: string) {
  await page.setViewportSize({ width: 800, height: 900 });
  await page.goto(url + "/learn/self/Z01.01");
  const ui = page.locator(".self");
  await ui.getByLabel("Hồ sơ làm nhạc").fill("QA10");
  await ui.getByLabel("Tên dự án").fill("Sổ riêng");
  await ui.getByRole("button", { name: "Mở sổ trên máy" }).click();
  await ui.getByText("Có hướng dẫn", { exact: true }).click();
  await ui.getByText("Bước tiếp theo", { exact: true }).click();
  return ui;
}

test("Beginner route @pc", async ({ page, server }) => {
  await page.goto(server.url + "/learn/self");
  const link = page.getByRole("link", { name: "Tôi chưa từng dùng DAW" });
  await link.waitFor({ state: "attached" });
  const path = await link.getAttribute("href");
  console.log("beginner", path);
  expect(path).toBe("/learn/self/Z01.01");
});

test("Readable lesson and modal @pc", async ({ page, server }, info) => {
  const ui = await draft(page, server.url);
  const sizes = await ui.locator("strong,h2").evaluateAll((nodes) =>
    nodes.map((n) => {
      const s = getComputedStyle(n);
      return [n.tagName, s.fontSize, s.marginBottom, s.maxWidth];
    }),
  );
  await ui.getByRole("link", { name: "Tự làm nhạc", exact: true }).click();
  const stay = ui.getByText("Ở lại", { exact: true });
  await stay.waitFor();
  console.log("geometry", sizes.slice(0, 8), await stay.boundingBox());
  await page.screenshot({ path: info.outputPath("dialog.png") });
  expect(sizes.some((s) => s[1] === "0px" || s[2] === "56px")).toBe(false);
  await expect(stay).toBeInViewport({ ratio: 1 });
  await expect(stay).toBeFocused();
  await page.keyboard.press("Escape");
  await expect(stay).toHaveCount(0);
  await expect(
    ui.getByRole("link", { name: "Tự làm nhạc", exact: true }),
  ).toBeFocused();
  await ui.getByRole("link", { name: "Tự làm nhạc", exact: true }).click();
  const leave = ui.getByRole("button", { name: "Lưu và rời đi" });
  await page.route("**/self/save", (r) => r.abort(), { times: 1 });
  await leave.click();
  await expect(ui.getByRole("dialog")).toContainText(/Chưa lưu/);
  await leave.click();
  await expect(page).toHaveURL(/learn\/self$/);
});

test("Resume saved step @pc", async ({ page, server }, info) => {
  const ui = await draft(page, server.url);
  await ui.getByText("Lưu nháp", { exact: true }).click();
  await expect(ui.getByRole("status")).toContainText("đã lưu");
  await page.goto(server.url + "/today");
  await page
    .getByRole("link", { name: /Tiếp tục.*Sổ riêng/ })
    .first()
    .click();
  await expect(ui.locator("h1")).toBeVisible();
  await page.screenshot({ path: info.outputPath("resume.png") });
  await expect(ui.getByText("Đổi sổ ở mục lục")).toBeVisible();
  await expect(ui.locator(".teaching")).toContainText(/2\s*\//);
  await expect(ui.locator(".teaching")).toBeInViewport();
});

test("PC notebook preview and restore @pc", async ({ page, server }, info) => {
  const ui = await draft(page, server.url);
  await ui.getByText("Lưu nháp", { exact: true }).click();
  await expect(ui.getByRole("status")).toContainText("đã lưu");
  await page.goto(server.url + "/profile");
  const download = page.waitForEvent("download");
  await page.getByText("Tải bản sao").click();
  const file = await download;
  expect(file.suggestedFilename()).toMatch(/\.zip$/);
  await page.getByLabel("Kiểm tra bản sao").setInputFiles(await file.path());
  await expect(page.getByText(/Có sổ học kèm theo/)).toBeVisible();
  await expect(
    page.getByText("Lượt lưu tự học").locator("..").locator("dd"),
  ).toHaveText("1");
  await expect(page.locator("code")).toHaveCount(0);
  await page.screenshot({ path: info.outputPath("preview.png") });
  await page.getByText("Xác nhận tạo bản phục hồi riêng").click();
  await expect(page.locator("code")).toContainText(/--copy [0-9a-f]{32}/);
});

test("PC lesson split window widths @pc", async ({ page, server }, info) => {
  await draft(page, server.url);
  for (const [width, height] of [
    [1280, 720],
    [1366, 768],
    [1440, 900],
    [1536, 864],
    [1920, 1080],
    [2560, 1440],
    [960, 1080],
    [800, 900],
  ]) {
    await page.setViewportSize({ width, height });
    await page.evaluate(() => document.fonts.ready);
    const ui = page.locator(".self");
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    expect(
      await ui
        .locator("strong,h2,label")
        .evaluateAll(
          (nodes) =>
            nodes.filter((n) => parseFloat(getComputedStyle(n).fontSize) === 0)
              .length,
        ),
    ).toBe(0);
    await ui.getByRole("link", { name: "Tự làm nhạc", exact: true }).click();
    const dialog = ui.getByRole("dialog");
    await expect(dialog).toBeInViewport({ ratio: 1 });
    await page.screenshot({ path: info.outputPath("leave-" + width + ".png") });
    await dialog.getByText("Ở lại").click();
    await expect(dialog).toHaveCount(0);
  }
});

test("PC two tabs cannot overwrite a newer notebook @pc", async ({
  page,
  server,
}) => {
  const a = await draft(page, server.url);
  const other = await page.context().newPage();
  const b = await draft(other, server.url);
  // An identical submission is an allowed retry. Make the stale edit different.
  await b.getByRole("button", { name: "Lùi một bước" }).click();
  await expect(b.getByText("THỰC HÀNH · 1 / 2")).toBeVisible();
  await a.getByText("Lưu nháp", { exact: true }).click();
  await expect(a.getByRole("status")).toContainText("đã lưu");
  const response = other.waitForResponse("**/self/save");
  await b.getByText("Lưu nháp", { exact: true }).click();
  expect((await response).status()).toBe(409);
  await expect(b.getByRole("status")).toContainText("Sổ đã thay đổi");
  await expect(b.getByText("Hủy sửa", { exact: true })).toBeVisible();
  await other.close();
  await page.reload();
  await a.getByLabel("Hồ sơ làm nhạc").fill("QA10");
  await a.getByLabel("Tên dự án").fill("Sổ riêng");
  await a.getByRole("button", { name: "Mở sổ trên máy" }).click();
  await expect(a.getByText("THỰC HÀNH · 2 / 2")).toBeVisible();
});

test("PC stay during save cancels departure @pc", async ({ page, server }) => {
  const ui = await draft(page, server.url);
  let release!: () => void;
  const gate = new Promise<void>((done) => (release = done));
  await page.route(
    "**/self/save",
    async (route) => {
      await gate;
      await route.continue();
    },
    { times: 1 },
  );
  await ui.getByRole("link", { name: "Tự làm nhạc", exact: true }).click();
  const request = page.waitForRequest("**/self/save");
  await ui.getByText("Lưu và rời đi", { exact: true }).click();
  await request;
  await page.keyboard.press("Escape");
  await expect(ui.getByRole("dialog")).toHaveCount(0);
  release();
  await expect(ui.getByRole("status")).toContainText("đã lưu");
  await expect(page).toHaveURL(/Z01.01$/);
});
