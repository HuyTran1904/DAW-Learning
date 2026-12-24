import {test} from "./server";
import {expect} from "@playwright/test";

const cases=["Bạn đừng tăng lên 100 BPM nhé","Anh đừng chuyển sang Mi thứ nhé","Làm ơn đừng giảm 5 BPM","Bạn đừng phát thử","Không đổi giọng, chuyển sang Mi thứ","Tăng 5 BPM rồi giảm 2 BPM giúp mình","Hạ xuống 80 BPM và phát lại","Đổi từ 88 lên 95","Đừng đổi từ 88 lên 100 BPM, chỉ phát lại","Giữ 88 BPM, đừng tăng. Chuyển sang Trap giúp mình","Cho mình thử ở 92 BPM nhưng đừng lưu","Bạn tăng giúp mình 5 BPM được không?"];
for (const [i,q] of cases.entries()){
  const bpm=[88,88,88,88,88,91,80,95,88,88,88,93][i], key="D";
  test("PC revision 701 Vietnamese edit "+q+" @pc",async({page,server})=>{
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
        expect(a.conversation?.composition).toMatchObject({key,bars:4,tempo:bpm,mode:"minor",style:i===9?"Trap":"R&B"});
        const count=text===q&&![6,8,10].includes(i)?0:2;
        expect(a.clips).toHaveLength(count);
        await expect(ui.locator("a[download$='.mid']")).toHaveCount(count);
        if(count)expect(a.demo_seconds).toBeCloseTo(960/(text===q&&i===10?92:bpm),4);
      }
    }
    expect(await page.locator("body").getAttribute("data-autoplay")).toBeNull();
  });
}
