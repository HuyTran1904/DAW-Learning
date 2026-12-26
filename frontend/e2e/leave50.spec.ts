import {test} from "./server";
import {expect} from "@playwright/test";

for(const via of ["sidebar","wav","back","change"]){
 test("PC protect unfinished song "+via+" @pc",async({page,server},info)=>{
  await page.goto(server.url+"/learn");
  await page.getByRole("link",{name:/Làm bài nhạc đầu tiên/}).click();
  const ui=page.locator(".songDesk");
  const open=async()=>{
    await ui.getByLabel("Hồ sơ làm nhạc").fill("Test");
    await ui.getByLabel("Tên bài",{exact:true}).fill("Vòng");
    await ui.getByText("Tạo hoặc mở bài").click();
  };
  await open();
  await ui.getByRole("button",{name:/9\. Bản xuất/}).click();
  const input=ui.getByLabel("Quyết định nghe");
  await input.fill("bản 1");await ui.getByText("Lưu dở").click();
  await expect(ui.getByText("Đã lưu bản 1")).toBeVisible();
  await input.fill("bản 2 cần giữ");
  const go=async()=>{
    if(via==="back")await page.goBack();
    else if(via==="change")await ui.getByText("Đổi bài").click();
    else if(via==="wav")await ui.getByText(/Mở đo WAV/).click();
    else await page.getByRole("link",{name:"Hôm nay",exact:true}).first().click();
  };
  await go();
  const dialog=page.getByRole("dialog",{name:/Thay đổi chưa lưu/});
  await expect(dialog).toBeVisible();
  await page.screenshot({path:info.outputPath("leave.png")});
  await dialog.getByText("Ở lại").click();
  await expect(input).toHaveValue("bản 2 cần giữ");
  await go();
  await page.route("**/api/v1/songs",async r=>{await r.fetch();await r.abort()},{times:1});
  await dialog.getByText("Lưu rồi đi").click();
  await expect(dialog).toContainText("Chưa xác nhận");
  await dialog.getByText("Lưu rồi đi").click();
  if(via!=="change"){
    await expect(page).not.toHaveURL(/learn\/song/);
    if(via==="back")await page.goForward();else await page.goto(server.url+"/learn/song");
  }
  await open();await expect(input).toHaveValue("bản 2 cần giữ");
  await expect(ui).toContainText("Đã mở bản 2");
 });
}
