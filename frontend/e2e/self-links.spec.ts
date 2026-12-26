import { test } from "./server";
import { expect } from "@playwright/test";
import type { Unit, Library } from "../src/models";

test("PC · open all old skills, check legacy links and no new mastery @pc", async ({
  page,
  server,
}) => {
  test.setTimeout(180000);
  const home = async (): Promise<Library> =>
    (await page.request.get(server.url + "/api/v1/home")).json();
  const before = await home();
  const units: Unit[] = await (
    await page.request.get(server.url + "/api/v1/self/units")
  ).json();
  expect(before.lessons).toHaveLength(65);
  for (const l of before.lessons) {
    const u = units.find((t) => t.legacy.includes(l.id));
    expect(u).toBeDefined();
    await page.goto(server.url + "/learn/" + l.id);
    await expect(page.locator("main h1")).toHaveText(l.title);
    await expect(page.locator(".lesson").first()).toBeVisible();
    await page
      .getByRole("link", { name: "Thực hành độc lập trên FL Studio" })
      .click();
    await expect(page.locator(".self h1")).toHaveText(u!.goal);
    await expect(
      page.locator('.self a[href="/learn/' + l.id + '"]'),
    ).toContainText(l.title);
  }
  expect((await home()).lessons).toEqual(before.lessons);
});

test("PC · all style listening, arranging and independent prompts open @pc", async ({
  page,
  server,
}) => {
  test.setTimeout(120000);
  await page.goto(server.url + "/learn/self");
  const ui = page.locator(".self");
  const field = ui.getByRole("combobox", { name: "Thể loại" });
  await expect(field.locator("option")).toHaveCount(15);
  const labels = await field.locator("option").allTextContents();
  const prompts = new Set<string>();
  for (const name of labels.slice(1)) {
    for (const id of ["P01.01", "A08.02", "A08.10"]) {
      await field.selectOption({ label: name });
      await ui.locator('a[href^="/learn/self/' + id + '?style="]').click();
      await expect(
        ui.getByRole("combobox", { name: "Đề phong cách" }),
      ).toHaveValue(name);
      const brief = ui
        .locator("label")
        .filter({ hasText: "Đề phong cách" })
        .locator("xpath=following-sibling::p[1]");
      await expect(brief).toBeVisible();
      prompts.add(await brief.innerText());
      await ui.getByRole("link", { name: "Tự làm nhạc", exact: true }).click();
    }
  }
  expect(prompts.size).toBe(42);
});
