import {test} from "./server";
import {expect} from "@playwright/test";

const cases:[string,string,number][]=[["Chưa muốn tăng lên 100 BPM","D",88],["Khoan hay chuyen sang Mi thu","D",88],["Tăng thêm 5 BPM","D",93],["Đừng đổi tempo, chỉ chuyển sang Mi thứ","E",88],["Đừng tăng lên 100 BPM, chỉ chuyển sang Mi thứ","E",88],["Giữ nguyên giọng, đừng chuyển sang Mi thứ","D",88],["Đừng phát thử","D",88],["Không giảm 5 bpm","D",88],["Giảm đi 5 BPM","D",83],["Không phải 88 BPM, ý mình là 95 BPM","D",95]];
for(const [q,key,bpm] of cases){
  test("PC isolated Vietnamese edit "+q+" @pc",async({page,server})=>{
    await page.goto(server.url+"/studio/analyze");
    await page.evaluate(()=>document.addEventListener("play",()=>document.body.dataset.autoplay="yes",true));
    const ui=page.locator(".mixCoach");
    for(const text of ["Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM",q,"Nghe thử"]){
      const input=ui.getByLabel("Câu hỏi cho Coach");
      await input.fill(text);
      const reply=page.waitForResponse(r=>r.url().includes("/mix-coach?")&&r.request().method()==="POST");
      await input.press("Enter");
      const a=await (await reply).json();
      await expect(ui.locator("article")).toContainText(a.summary);
      if(text===q||text==="Nghe thử"){
        expect(a.conversation?.composition).toMatchObject({key,bars:4,tempo:bpm,mode:"minor",style:"R&B"});
        const count=text===q?0:2;
        expect(a.clips).toHaveLength(count);
        await expect(ui.locator("a[download$='.mid']")).toHaveCount(count);
        if(count)expect(a.demo_seconds).toBeCloseTo(960/bpm,4);
      }
    }
    expect(await page.locator("body").getAttribute("data-autoplay")).toBeNull();
  });
}
