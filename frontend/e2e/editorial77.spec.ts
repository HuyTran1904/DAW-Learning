import {test,expect} from "@playwright/test";
import {pathToFileURL} from "node:url";
if(process.env.DAW_REVIEW_DESK)test("Local unsigned editorial queue and filters @pc",async({page})=>{
  await page.goto(pathToFileURL(process.env.DAW_REVIEW_DESK!).href);
  await expect(page.locator("output")).toHaveText("500 phiếu");
  await page.getByLabel("Nhóm").selectOption("review");
  await expect(page.locator("output")).toHaveText("52 phiếu");
  await page.getByLabel("Nhóm").selectOption("");
  await page.locator("#filter").fill("Chưa chỉ định");
  await expect(page.locator("output")).toHaveText("318 phiếu");
  await page.getByRole("link").click();
  await expect(page.locator("article")).toHaveCount(500);
});
