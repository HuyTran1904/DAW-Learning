import { expect, type Page } from "@playwright/test";
import { test } from "./server";

async function identify(page:Page,name="Ca khúc"){
  await page.getByLabel("Hồ sơ làm nhạc").fill("Mai");
  await page.getByLabel("Tên bài",{exact:true}).fill(name);
  await page.getByText("Tạo hoặc mở bài").click();
  await expect(page.locator(".songGrid")).toBeVisible();
}
for(const vocal of [true,false])test("PC simulated first song and revision "+(vocal?"vocal":"instrumental")+" @pc",async({page,server},info)=>{
  test.setTimeout(90000);
  await page.goto(server.url+"/learn");
  await page.getByRole("button",{name:"Bổ trợ",exact:true}).press("Enter");
  const song=page.getByRole("menuitem",{name:"Làm bài nhạc đầu tiên",exact:true});
  await expect(song).toHaveAttribute("href","/learn/song");
  await song.press("Enter");
  await identify(page);
  page.setDefaultTimeout(5000);
  const ui=page.locator(".songDesk");
  const click=(s:string)=>ui.getByText(s,{exact:true}).click();
  if(!vocal)await ui.getByLabel("Có lời").uncheck();
  for(let i=1;i<=10;i++){
    if([2,6,9].includes(i)){
      await page.reload();
      await identify(page);
    }
    await expect(ui).toContainText("Chặng "+i+"/10");
    if(i===2){
      await page.clock.setFixedTime(new Date("2026-12-24T09:00:00+07:00"));
    }
    if(i===1){
      await page.screenshot({path:info.outputPath("idea.png")});
      await ui.getByRole("button",{name:/Nghe A\/B/}).click();
      await click("A · Bản đầu");
    }
    if(i===3){
      await ui.getByText(/Nộp bài · MIDI/).click();
      for(const shift of [24,12]){
        const buffer=Buffer.from("4d546864000000060000000101e04d54726b00000015189024530c8024008e749024530c80240000ff2f00","hex");
        buffer[22]=shift;
        await ui.getByLabel("Bài MIDI").setInputFiles({name:"take.mid",mimeType:"audio/midi",buffer});
        await click("Kiểm tra bài");
        await click("Ghi lần đo vào nhật ký");
      }
      await expect(ui.locator(".measureCard")).toContainText("25 ms → 12.5 ms");
      await expect(ui.getByText(/GROOVE · studio-1/)).toBeVisible();
      await click("Giữ A");
      await expect(ui.getByLabel("Quyết định nghe")).toHaveValue("Giữ A");
      await ui.locator("article").screenshot({path:info.outputPath("feedback.png")});
      await ui.locator(".measureCard").screenshot({path:info.outputPath("measure.png")});
    }
    if(i===6){
      await click("Đổi bài");await identify(page,"Một bài khác");
      await expect(ui).toContainText("Chặng 1/10");
      await click("Đổi bài");await identify(page);
      await expect(ui).toContainText("Chặng 6/10");
    }
    await ui.getByLabel("Quyết định nghe").fill("Nghe lại ô "+i);
    await ui.getByRole("combobox",{name:"Trạng thái"}).selectOption("checked");
    await click(i===10?"Lưu tổng kết":"Lưu và tiếp tục");
    await expect(ui.getByRole("status").first()).toHaveText("Đã lưu bản "+i);
  }
  await click("Bắt đầu bài thứ hai");
  await identify(page,"Bài hai");
  await expect(ui).toContainText("Chặng 1/10");
});
test("PC retry lost reply, stale tab, dependency change and restore @pc",async({page,server,context})=>{
  await page.goto(server.url+"/learn/song");
  await identify(page);
  const button=(name:string)=>page.getByRole("button",{name,exact:true});
  await page.getByRole("combobox",{name:"Trạng thái"}).selectOption("skipped");
  await button("Lưu dở").click();
  await expect(page.getByText(/Cần ghi lý do/)).toBeVisible();
  await page.getByLabel("Quyết định nghe").fill("Bắt đầu từ hợp âm");
  await page.route("**/api/v1/songs",async r=>{await r.fetch();await r.abort()},{times:1});
  await button("Lưu dở").click();
  await button("Gửi lại cùng lượt").click();
  await expect(page.getByText("Đã lưu bản 1")).toBeVisible();
  const tab=await context.newPage();
  await tab.goto(page.url());await identify(tab);
  await page.getByLabel("Đoạn trên Playlist").fill("Hook");
  await expect(page.getByRole("alert")).toContainText("Mục tiêu đã đổi");
  await button("Lưu dở").click();
  await expect(page.getByText("Đã lưu bản 2")).toBeVisible();
  await tab.getByText("Lưu dở").click();
  await expect(tab.getByText(/Tab khác đã lưu/)).toBeVisible();
  await tab.close();
  await page.getByText(/Lịch sử · bản 2/).click();
  await button("Xem bản cũ").click();
  await expect(page.getByLabel("Đoạn trên Playlist")).toHaveValue("Ô 1–8");
  await button("Lưu dở").click();
  await expect(page.getByText("Đã lưu bản 3")).toBeVisible();
});
