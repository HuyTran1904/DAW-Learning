import { test } from "./server";
import { expect } from "@playwright/test";
for(const mode of ["Hỏi kiến thức","Phân tích bài"]){
 test("PC scoped questions and compact upload "+mode+" @pc",async({page,server},info)=>{
  const errors:string[]=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("console",m=>{if(m.type()==="error")errors.push(m.text())});
  await page.setViewportSize({width:1366,height:768});
  await page.goto(server.url+"/studio/analyze");
  await expect(page.getByText("Thêm tệp",{exact:true})).toBeVisible();
  const ui=page.locator(".mixCoach");
  await ui.getByRole("button",{name:mode,exact:true}).click();
  const field=ui.getByLabel("Câu hỏi cho Coach");
  for(const [q,cue] of [
    ["Tăng velocity kick và giảm velocity hi hat","thấp hơn"],
    ["Không có Fruity Limiter, nén bass theo kick sao?","plugin"],
    ["Nốt đã đánh bằng MIDI lưu thế nào?","score log"],
    ["Tách hat khỏi Clap trong Pattern","Ctrl+X"],
    ["Giữ velocity, chỉ rút ngắn nốt trong Piano roll","sang trái"]
  ]){
    await field.fill(q);
    const req=page.waitForResponse(r=>r.url().includes("/mix-coach?"));
    await field.press("Enter");
    expect((await req).ok()).toBeTruthy();
    const action=ui.locator("article.auroraCoachReply .firstAction").first();
    await expect(action).toContainText(cue);
    await expect(action).toBeInViewport();
    if(q.startsWith("Tăng"))await page.screenshot({path:info.outputPath("two.png")});
  }
  expect(errors).toEqual([]);
 });
}
