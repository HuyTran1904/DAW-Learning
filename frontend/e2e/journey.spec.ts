import { expect } from "@playwright/test";
import { test } from "./server";
for (const width of [1366, 390])
  test(
    "journey " + width,
    { tag: width >= 1280 ? "@pc" : "@compact" },
    async ({ page, server }) => {
      await page.setViewportSize({ width, height: 844 });
      await page.goto(server.url + "/today");
      await page.getByText("Ghi thêm 15 phút").click();
      await expect(page.getByText("15 phút tuần này")).toBeVisible();
      await page.getByText("Hành trình của tôi").click();
      await page.getByLabel("Mục tiêu học").selectOption("bass_808");
      await expect(page.getByText("Toàn bộ bài")).toBeVisible();
      await page.reload();
      await expect(page.getByLabel("Mục tiêu học")).toHaveValue("bass_808");
      const state = await (
        await page.request.get(server.url + "/api/v1/home")
      ).json();
      expect(
        await page
          .locator(".row")
          .evaluateAll((links) =>
            links.map((l) => l.getAttribute("href")?.split("/").pop()),
          ),
      ).toEqual(state.path);
      await page.getByLabel("Tìm bài").fill("duong di tin hieu");
      await page.getByRole("link", { name: /Đường đi tín hiệu/ }).click();
      await page.getByText("Ghi thêm 15 phút cho bài này").click();
      await expect(page.getByText("30 phút tuần này")).toBeVisible();
      await page.goBack();
      await expect(page.getByLabel("Tìm bài")).toHaveValue("duong di tin hieu");
      await page.goto(server.url + "/learn/not_a_lesson");
      await expect(
        page.getByRole("heading", { name: "Hành trình của tôi" }),
      ).toBeVisible();
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth),
      ).toBeLessThanOrEqual(width);
    },
  );
