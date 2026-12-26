import { test } from "./server";
import { expect } from "@playwright/test";
for (const [id, name, value] of [
  ["P03.05", "Nhạc cụ", "808 Bass"],
  ["I04.05", "Kỹ thuật", "Ghép lượt"],
  ["F05.06", "So sánh", "Pan"],
  ["R04.03", "Độ dài", "8"],
])
  test(
    "Open listening tool from " + id + " without losing work @pc",
    async ({ page, server }, info) => {
      await page.goto(server.url + "/learn/self/" + id);
      const ui = page.locator(".self");
      await ui.getByLabel("Hồ sơ làm nhạc").fill("QA");
      await ui.getByLabel("Tên dự án").fill("Đối chiếu");
      await ui.getByRole("button", { name: "Mở sổ trên máy" }).click();
      await ui.locator("#stages10").getByText("Nghe thử").click();
      const link = ui.locator(".listen10 a.action10");
      await expect(link).toBeVisible();
      if (id === "F05.06")
        await page.screenshot({ path: info.outputPath("audition.png") });
      const next = page.waitForEvent("popup");
      await link.press("Enter");
      const lab = await next;
      await expect(
        lab.getByLabel(name).filter({ visible: true }).first(),
      ).toHaveValue(value);
      if (id === "I04.05") {
        await expect(lab.locator("header")).toContainText(
          "Studio · Thực hành FL Studio",
        );
        await expect(lab.getByLabel("Sơ đồ", { exact: true })).toHaveCount(0);
        await expect(lab.getByText(/hai WAV từ cùng vạch đầu/)).toBeVisible();
        await lab.screenshot({ path: info.outputPath("voice.png") });
      }
      await lab.close();
      await expect(link).toBeVisible();
    },
  );
