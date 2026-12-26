import { test } from "./server";
import { expect } from "@playwright/test";
import type { Advice } from "../src/models";

for (const cloud of [false,true]){
  test("PC protects the loop and teaches each intent "+(cloud?"with cloud selected":"offline")+" @pc",async({page,server},info)=>{
    await page.setViewportSize(cloud?{width:1920,height:1080}:{width:1366,height:768});
    await page.goto(server.url+"/profile");
    const settings=page.locator(".cloudSettings");
    await expect(settings).toContainText("đang giữ");
    if(cloud){
      await settings.getByText("Đồng ý dùng Gemini").click();
      await expect(settings.getByText("Kiểm tra Gemini",{exact:true})).toBeVisible();
    }
    await page.goto(server.url+"/studio/analyze");
    const ui=page.locator(".mixCoach");
    if(cloud)await expect(ui).toContainText("gemini-helium");
    const input=ui.getByLabel("Câu hỏi cho Coach");
    async function ask(text:string){
      const pending=page.waitForResponse(r=>r.url().includes("/mix-coach?"));
      await input.fill(text);
      await input.press("Enter");
      const a:Advice=await (await pending).json();
      await expect(ui.locator("article")).toContainText(a.summary);
      expect(a.cloud?.calls??0).toBe(0);
      await expect(ui.locator("article")).not.toContainText("Gemini · Đã xác thực");
      return a;
    }
    expect((await ask("Bạn ơi cho mình hỏi EQ là gì vậy?")).summary).toContain("âm sắc");
    const sc=await ask("Sidechain compression dùng như thế nào vậy?");
    expect(sc.sources?.[0].id).toContain("fl-duck");
    await expect(ui.locator("article")).toContainText("kick");
    await ask("Lời hát khó nghe, phần điệp khúc yếu hơn verse và kick bị bass che");
    await expect(ui.locator("article")).toContainText("Còn lại");
    await page.screenshot({path:info.outputPath("guided.png")});
    expect((await ask("Còn phần kia thì sao?")).summary).toContain("giọng");
    expect((await ask("Còn phần kia thì sao?")).summary).toContain("stem");
    const first=await ask("Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM");
    for(const text of ["Tôi vẫn chưa muốn tăng lên 100 BPM","Tam thoi dung tang len 110 BPM nhe","Giờ mình chưa muốn đổi sang Mi thứ","Bạn nghĩ sao nếu mình tăng lên 100 BPM?","Bạn mình bảo ‘tăng lên 110 BPM’, mình chưa muốn"]){
      const a=await ask(text);
      expect(a.conversation).toEqual(first.conversation);
      expect(a.clips).toHaveLength(0);
    }
    expect((await ask("Tăng thêm 5 BPM")).conversation?.composition).toMatchObject({key:"D",tempo:93,bars:4,mode:"minor"});
    await ask("Hoàn tác");
    const a=await ask("Nghe thử");
    expect(a.clips?.length).toBe(2);
    expect(a.conversation?.composition).toEqual(first.conversation?.composition);
  });
}
