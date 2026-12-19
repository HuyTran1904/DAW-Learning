import { test } from "./server";
import { expect } from "@playwright/test";
for (const width of [1366, 390])
  test(
    "projects " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ server, page }) => {
      await page.setViewportSize({ width, height: 844 });
      await page.goto(server.url + "/learn/course");
      await page.getByText("Nâng cao · Nhập CSV").click();
      await page.getByLabel("Tệp đề cương").setInputFiles({
        name: "course.csv",
        mimeType: "text/csv",
        buffer: Buffer.from(
          "lesson,skill,resource,due\nBài thử,pulse,Sách,2026-12-20",
        ),
      });
      page.once("dialog", (d) => d.accept());
      await page.getByRole("button", { name: "Nhập đề cương" }).click();
      await expect(page.getByText("Bài thử")).toBeVisible();
      await page.getByText(/Mở bài ·/).click();
      await expect(page).toHaveURL(/learn\/pulse$/);
      await page.goto(server.url + "/studio/portfolio");
      await page.getByLabel("Tên dự án").fill("Dự án thử");
      await page.getByLabel("Thể loại").fill("Trap");
      await page.getByText("Lưu hồ sơ").click();
      await expect(page.getByText("Đã lưu hồ sơ")).toBeVisible();
      await page.reload();
      await page.getByLabel("Hồ sơ dự án").selectOption("Dự án thử");
      await expect(page.getByLabel("Thể loại")).toHaveValue("Trap");
      await page.getByText("Phiếu bàn giao").click();
      await page.locator("[name=audio]").setInputFiles({
        name: "export.wav",
        mimeType: "audio/wav",
        buffer: await (
          await page.request.get(server.url + "/api/v1/lessons/pulse/audio")
        ).body(),
      });
      for (const key of ["version", "credits", "sources", "reviewer"])
        await page.locator("[name=" + key + "]").fill("Test");
      const event = page.waitForEvent("download");
      await page.getByText("Tạo hoặc kiểm tra phiếu").click();
      await expect(page.getByText("Đã tạo phiếu bàn giao")).toBeVisible();
      await page
        .locator("[name=sheet]")
        .setInputFiles(await (await event).path());
      await page.getByText("Tạo hoặc kiểm tra phiếu").click();
      await expect(page.getByText(/Tệp khớp phiếu/)).toBeVisible();
    },
  );
