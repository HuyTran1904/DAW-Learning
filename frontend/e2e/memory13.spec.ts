import { test } from "./server";
import { expect } from "@playwright/test";

test("PC private practice book across sessions @pc",async({page,server},info)=>{
  test.setTimeout(60000);
  await page.setViewportSize({width:1366,height:768});
  const ui=page.locator(".studies");
  const drawer=ui.locator(".memory13");
  async function open(){
    await page.goto(server.url+"/learn/song?style=pop");
    await page.getByLabel("Hồ sơ làm nhạc").fill("Phòng tập");
    await page.getByLabel("Tên bài").fill("Đón phách");
    await page.getByLabel("Dùng Modern Pop cho bài mới").check();
    await page.getByRole("button",{name:"Tạo hoặc mở bài"}).press("Enter");
    await ui.locator(":scope > summary").press("Enter");
    await drawer.locator(":scope > summary").press("Enter");
  }
  await open();
  await drawer.getByText("Bật lưu sổ").press("Enter");
  const toggle=drawer.getByLabel("Gợi ý theo sổ luyện tập");
  await toggle.check();
  await expect(drawer).toContainText("Chưa đủ lượt");
  await drawer.getByLabel("Mục tiêu tự chọn").selectOption("dynamics");
  await expect(drawer).toContainText("Graph Editor");
  const mid=await ui.locator("a[download]").first().getAttribute("href");
  await ui.getByLabel(/Tôi chọn mục tiêu/).check();
  await ui.getByLabel("Bản MIDI A").setInputFiles({name:"a.mid",mimeType:"audio/midi",buffer:Buffer.from(mid!.split(",")[1],"base64")});
  const save=drawer.getByText("Ghi lượt A vào sổ");
  await save.press("Enter");
  await expect(drawer).toContainText("Đã lưu số đo");
  await save.press("Enter");
  await expect(drawer).toContainText("Đã có lượt này");
  await drawer.scrollIntoViewIfNeeded();
  await page.screenshot({path:info.outputPath("memory.png")});
  await server.restart();
  await open();
  await expect(drawer).toContainText("Graph Editor");
  await drawer.getByText(/Xem và quản lý 1 lượt/).press("Enter");
  await expect(drawer.getByText(/Trùng mẫu/)).toBeVisible();
  await drawer.getByText("Tắt lưu sổ").press("Enter");
  await expect(drawer.getByText(/Graph Editor/)).toHaveCount(0);
  await drawer.getByText("Xóa sổ hồ sơ").press("Enter");
  await drawer.getByText("Xác nhận xóa sổ").press("Enter");
  await expect(drawer).toContainText("Đã xóa sổ");
  await drawer.getByText("Tải lại sổ").press("Enter");
  await expect(drawer.getByText(/Xem và quản lý/)).toHaveCount(0);
});
