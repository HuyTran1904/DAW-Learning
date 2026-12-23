import {expect, type Page} from "@playwright/test";
import {test} from "./server";

test("PC memory deletion reaches the other tab without reviving a cleared goal @pc",async({page,server,context})=>{
  async function enter(p:Page){
    await p.goto(server.url+"/studio/analyze");
    await p.getByText(/Ghi nhớ trên máy ·/).click();
    await p.getByLabel("Hồ sơ Coach").fill("Bài thử");
    await p.getByLabel("Dự án học").fill("Nhịp");
  }
  await enter(page);
  await page.getByLabel("Mục tiêu dài hạn").fill("Giữ nhịp");
  await page.getByText("Lưu mục tiêu và bài ôn").click();
  const second=await context.newPage();
  await enter(second);
  await second.getByText("Mở hồ sơ",{exact:true}).click();
  await expect(second.getByLabel("Mục tiêu dài hạn")).toHaveValue("Giữ nhịp");
  await page.getByText("Xóa dữ liệu dự án").click();
  await expect(second.getByLabel("Mục tiêu dài hạn")).toHaveValue("");
  await second.getByText("Lưu mục tiêu và bài ôn").click();
  await expect(second.getByText(/Hồ sơ đã có bản lưu khác/)).toBeVisible();
  expect(await second.evaluate(()=>Object.keys(localStorage).filter(k=>k.startsWith("daw-coach-v1/")))).toEqual([]);
});
