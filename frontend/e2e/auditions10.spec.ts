import { test } from "./server";
import { expect } from "@playwright/test";
import { contrasts } from "../src/contrasts10";
import { lessonDemos } from "../src/lessonDemo10";
import type { DeepLesson, UnitCard } from "../src/models";

test("Audit real stage availability and lesson links across the 350 IDs @pc", async ({
  page,
  server,
}) => {
  test.setTimeout(600000);
  const index: UnitCard[] = await (
    await page.request.get(server.url + "/api/v1/self/index")
  ).json();
  expect(new Set(index.map((c) => c.id)).size).toBe(350);
  const requests: string[] = [];
  page.on("request", (request) => {
    if (
      !request.url().startsWith(server.url + "/") &&
      /^https?:/.test(request.url())
    )
      requests.push(request.url());
  });
  await page.setViewportSize({ width: 960, height: 1080 });
  let interactive = 0,
    empty = 0,
    direct = 0,
    normal = 0;
  const ui = page.locator(".self");
  for (const card of index) {
    const id = card.id;
    const data: DeepLesson = await (
      await page.request.get(server.url + "/api/v1/self/lesson/" + id)
    ).json();
    expect(data.id).toBe(id);
    await page.goto(server.url + "/learn/self/" + id);
    await ui.getByLabel("Hồ sơ làm nhạc").fill("QA");
    await ui.getByLabel("Tên dự án").fill("Kiểm liên kết");
    await ui.getByRole("button", { name: "Mở sổ trên máy" }).click();
    const bar = ui.locator("#stages10");
    await expect(bar, id).toBeVisible();
    const listen = bar.getByRole("button", { name: "Nghe thử", exact: true });
    if (data.media === "none") {
      await expect(listen, id).toHaveCount(0);
      expect(lessonDemos[id]).toBeUndefined();
      empty++;
    } else {
      await listen.press("Enter");
      const example = lessonDemos[id];
      const panel = ui.locator(".listen10");
      await expect(panel, id).toContainText(data.compare);
      await expect(panel.locator("a"), id).toHaveAttribute(
        "href",
        example?.href ?? "/studio/sound",
      );
      if (example) {
        await expect(panel, id).toContainText(example.check);
        direct++;
      } else {
        normal++;
        const c = contrasts[id];
        if (c) {
          interactive++;
          await expect(panel, id).toContainText(c.ask);
          await expect(panel.locator(".player10 svg path[d]"), id).toHaveCount(
            3,
          );
          await expect(panel.locator(".player10"), id).toContainText(
            "X trùng với",
          );
          await panel
            .getByText("Dùng WAV của tôi", { exact: true })
            .press("Enter");
        }
        await expect(panel, id).toContainText(data.predict);
        await expect(panel, id).toContainText(data.marker);
        await expect(
          panel.getByLabel("WAV A", { exact: true }),
          id,
        ).toBeVisible();
        await expect(
          panel.getByText("Mở hai đoạn", { exact: true }),
          id,
        ).toBeDisabled();
      }
    }
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
      id,
    ).toBe(true);
    if ((normal + direct + empty) % 50 === 0)
      console.log("Audited", id, { empty, normal, direct });
  }
  expect({ interactive, normal, direct, empty }).toEqual({
    interactive: 78,
    normal: 212,
    direct: 68,
    empty: 70,
  });
  expect(requests).toEqual([]);
  expect(direct).toBe(Object.keys(lessonDemos).length);
});
