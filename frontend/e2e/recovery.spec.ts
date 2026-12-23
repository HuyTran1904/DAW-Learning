import { expect } from "@playwright/test";
import { test } from "./server";

test(
  "retry after shutdown and protect stale tab",
  { tag: "@pc" },
  async ({ server, context }) => {
    const [a, b] = await Promise.all([context.newPage(), context.newPage()]);
    for (const page of [a, b]) {
      await page.goto(server.url + "/practice/clap");
      await expect(page.getByText(/Bước 14/)).toBeVisible();
    }
    await server.stop();
    await a.getByLabel("Sang trái").click();
    await expect(a.getByText("Chưa lưu")).toBeVisible();
    await expect(a.getByText(/Bước 13/)).toBeVisible();
    await server.restart();
    await a.getByText("Thử lại").click();
    await expect(a.getByText("Đã lưu nháp")).toBeVisible();
    await b.getByLabel("Sang phải").click();
    await expect(b.getByText("Xung đột bản nháp")).toBeVisible();
    await a.reload();
    await expect(a.getByText(/Bước 13/)).toBeVisible();
    await a.route(
      "**/attempts",
      async (route) => {
        await route.fetch();
        await route.abort();
      },
      { times: 1 },
    );
    await a.getByText("Kiểm tra bài").click();
    await expect(a.getByText(/Lỗi nộp/)).toBeVisible();
    await a.getByText("Kiểm tra bài").click();
    await expect(a.getByText(/Đạt mục tiêu/)).toBeVisible();
    const response = await a.request.get(server.url + "/api/v1/home");
    expect((await response.json()).results).toHaveLength(1);
    for (let attempt = 0; attempt < 5; attempt++) {
      await server.restart();
      const restored = await a.request.get(server.url + "/api/v1/home");
      expect((await restored.json()).results).toHaveLength(1);
    }
  },
);
