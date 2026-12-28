import {test} from "./server";
import {expect} from "@playwright/test";

for(const [name,prompt,follow,cue] of [
 ["không dấu","tang velocity kick","giam velocity snare","thấp hơn"],
 ["cái sau","Tăng velocity kick và hạ velocity hi-hat","Cái sau","kênh hi-hat"],
 ["thay đích","Giảm velocity kick","Làm giống vậy nhưng cho snare","kênh snare"],
 ["sửa lời","Tăng velocity kick","Giảm velocity snare, à nhầm, tăng velocity hi hat","kênh hi-hat"],
 ["đổi bài","Tăng velocity kick","Mở Piano roll thế nào?","F7"],
 ["khó nghe","Nâng lực đánh snare","Em làm rồi mà không được","Solo snare"],
 ["bị loại","Máy chưa cài Limiter, nén bass theo kick","Vậy làm tiếp sao?","plugin"],
]){
 test("PC tutor "+name+" @pc",async({page,server},info)=>{
   await page.setViewportSize({width:1366,height:768});
   await page.goto(server.url+"/studio/analyze");
   const input=page.getByLabel("Câu hỏi cho Coach");
   const answer=page.locator("article.auroraCoachReply");
   for(const text of [prompt,follow]){
     await input.fill(text);
     const next=page.waitForResponse(r=>r.url().includes("/mix-coach?"));
     await input.press("Enter");
     await expect(answer).toContainText((await (await next).json()).summary);
   }
   await expect(answer.locator(".firstAction").first()).toContainText(cue);
   if(name==="khó nghe")await page.screenshot({path:info.outputPath("adapt.png")});
   await input.fill("x".repeat(480));
   await input.press("Shift+Enter");
   await expect(input).toHaveValue("x".repeat(480)+"\n");
 });
}

test("PC stop a delayed question and keep the draft offline @pc",async({page,server})=>{
 await page.goto(server.url+"/studio/analyze");
 const input=page.getByLabel("Câu hỏi cho Coach");
 await input.fill("Hạ velocity kick");
 await page.route("**/mix-coach?*",route=>route.abort());
 await input.press("Enter");
 await expect(page.locator(".mixCoach")).toContainText("Chưa nhận được");
 await expect(input).toHaveValue("Hạ velocity kick");
 await page.unroute("**/mix-coach?*");
 let release!:()=>void;
 const gate=new Promise<void>(r=>{release=r});
 await page.route("**/mix-coach?*",async route=>{await gate;await route.continue().catch(()=>{})});
 await input.press("Enter");
 await page.getByRole("button",{name:"Hủy",exact:true}).press("Enter");
 release();
 await expect(page.locator("article.auroraCoachReply")).toHaveCount(0);
});

test("PC two tabs keep independent previews and keyboard focus @pc",async({context,page,server})=>{
 const second=await context.newPage();
 for(const [i,p] of [page,second].entries()){
  await p.goto(server.url+"/studio/analyze");
  const input=p.getByLabel("Câu hỏi cho Coach");
  await input.fill(i?"Giảm velocity snare":"Tăng velocity kick");
  await input.press("Enter");
  await expect(p.locator(".firstAction").first()).toContainText(i?"snare":"kick");
 }
 await page.bringToFront();
 await page.setViewportSize({width:1366,height:768});
 await expect(page.locator(".firstAction").first()).toContainText("kick");
 await second.close();
});

test("PC notebook optional, reopen, forget and erase @pc",async({page,server})=>{
 async function open(){
   await page.goto(server.url+"/studio/analyze");
   await page.getByText("Chọn bài tiếp theo từ sổ trên máy").press("Enter");
   await page.getByLabel("Tên hồ sơ kèm mã nếu có").fill("Thử #15");
   await page.getByText(/Sổ luyện tập trên máy/).press("Enter");
 }
 await open();
 await page.getByText("Bật lưu sổ").press("Enter");
 await expect(page.getByLabel("Gợi ý theo sổ luyện tập")).not.toBeChecked();
 await server.restart();await open();
 await expect(page.getByText("Tắt lưu sổ")).toBeVisible();
 await page.getByText(/Xem và quản lý 0 lượt/).press("Enter");
 await page.getByText("Xóa sổ hồ sơ").press("Enter");
 await page.getByText("Xác nhận xóa sổ").press("Enter");
 await expect(page.getByText("Bật lưu sổ")).toBeVisible();
});

test("PC private blind response remains local @pc",async({page,server})=>{
 await page.goto(server.url+"/practice/clap?mode=listen");
 await page.getByText("Nghe một vòng",{exact:true}).click();
 await page.getByText("Dừng nghe",{exact:true}).click();
 await page.goto(server.url+"/studio/analyze");
 const input=page.getByLabel("Câu hỏi cho Coach");
 await input.fill("Cho mình đáp án tiếng clap");await input.press("Enter");
 await expect(page.locator(".mixCoach")).toContainText("hoàn tất lượt tự kiểm");
 await expect(page.getByText("Gemini · gia sư",{exact:true})).toHaveCount(0);
});

test("PC sharing disabled on empty profile @pc",async({page,server})=>{
 await page.goto(server.url+"/studio/analyze");
 const sent:string[]=[];
 page.on("request",r=>{if(r.url().endsWith("teacher15/send"))sent.push(r.url())});
 await page.getByText("Gemini · gia sư",{exact:true}).click();
 const input=page.getByLabel("Câu hỏi cho Coach");
 await input.fill("Tăng velocity kick, giảm velocity hi hat");
 await input.press("Enter");
 await expect(page.locator(".tutor15")).toContainText("Chưa có khóa");
 await page.getByText("Dừng gửi · về ngoại tuyến",{exact:true}).click();
 await expect(page.locator(".mixCoach")).toContainText("Đã thu hồi");
 expect(sent).toEqual([]);
});
