import { test } from "./server";
import { expect } from "@playwright/test";
import type { Advice } from "../src/models";

for(const [width,height,zoom] of [[1366,768,1],[1536,864,1.25],[1920,1080,1]]) {
  test("PC FL Studio decisions and cancellation "+width+" @pc",async({page,server},info)=>{
    const errors:string[]=[];
    page.on("pageerror",e=>errors.push(e.message));
    page.on("console",m=>{if(m.type()==="error") errors.push(m.text())});
    await page.setViewportSize({width,height});
    await page.goto(server.url+"/studio/analyze");
    await page.evaluate(z=>document.documentElement.style.zoom=String(z),zoom);
    const ui=page.locator(".mixCoach"), article=ui.locator("article.auroraCoachReply");
    const input=ui.getByLabel("Câu hỏi cho Coach");
    const pending=()=>page.waitForResponse(r=>r.url().includes("/mix-coach?"));
    async function ask(text:string){
      await input.fill(text);
      const request=pending();
      await input.press("Enter");
      const response=await request;
      expect(response.status()).toBe(200);
      const a:Advice=await response.json();
      await expect(article).toContainText(a.summary);
      expect(a.cloud?.calls??0).toBe(0);
      expect(await article.evaluate(n=>n.scrollWidth-n.clientWidth)).toBeLessThanOrEqual(2);
      return a;
    }
    for(const [question,cue] of [
      ["Đọc tick từ file WAV","MIDI"],
      ["Tính RMS từ MIDI","WAV"],
      ["Muốn đảo cực tín hiệu trên Mixer","Invert phase"],
      ["Trong NewTone dịch vài cent với Fine tune","Fine tune"],
      ["Cho em bài tập với Quantizer sensitivity để sửa nốt gần lưới","Sensitivity"],
      ["Lo Ctrl A trong Piano roll, bo chon sao?","Ctrl+D"],
      ["Chuột có tiếng, phím đàn im","MIDI activity"],
      ["Lưu nốt MIDI vừa chơi quên ghi","Dump score log"],
      ["Lưu project có MIDI, bản Trial","Save as"],
      ["Ghi nốt vào pattern từ bây giờ","Record"],
      ["Hi-hat chói nhưng không dùng EQ","mẫu"],
      ["Hi hat nhỏ quá","gain"],
      ["Chỉnh Pitch variation trong NewTone","Pitch variation"],
      ["Tách hi-hat sang pattern khác giữ clap","Split by channel"],
      ["Giảm velocity rồi tăng độ dài nốt","thấp hơn"],
      ["Nén bass theo kick nhưng không dùng Fruity Limiter","plugin"],
      ["Vậy làm tiếp thế nào?","plugin"]
    ]) {
      await ask(question);
      await expect(article.locator(".firstAction")).toContainText(cue);
      if(cue==="plugin") await expect(article).not.toContainText(/fruity limiter/i);
      if(cue==="thấp hơn"){
        await expect(article.locator(".firstAction")).toContainText("sang phải");
        await expect(article.locator("kbd")).not.toHaveText(["F6","F7","F9"]);
        await expect(article).not.toContainText("Khi cần thêm khoảng nghỉ");
        await article.screenshot({path:info.outputPath("direction.png")});
      }
    }
    await ui.getByRole("button",{name:"Cuộc trò chuyện mới"}).press("Enter");
    const lesson=await ask("Cho em một bài thử với Fruity Phaser để tạo chuyển động chậm.");
    expect(lesson.practice).toBeTruthy();
    const cue=lesson.reflection?.startsWith(lesson.verify+" ")?
      lesson.reflection.slice(lesson.verify.length).trim():lesson.reflection;
    expect(cue).toBeTruthy();
    const prompt=article.getByText(cue!,{exact:true});
    await expect(prompt).toBeVisible();
    expect(await prompt.evaluate(el=>el.getBoundingClientRect().top >=
      (el.closest("article")?.querySelector(":scope > small:last-of-type")?.getBoundingClientRect().bottom??0))).toBeTruthy();
    await article.screenshot({path:info.outputPath("separation.png")});
    const base=await ask("Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM");
    expect((await ask("Tăng lên 105 BPM ổn ko?")).conversation).toEqual(base.conversation);
    const demo=await ask("Nghe thử ở 96 BPM");
    expect(demo.conversation).toEqual(base.conversation);
    let applies=0;
    page.on("request",r=>{if(r.url().includes("/mix-coach?")) applies++});
    const done=pending();
    await ui.getByRole("button",{name:"Áp dụng bản thử",exact:true}).evaluate(el=>{
      (el as HTMLButtonElement).click();
      (el as HTMLButtonElement).click();
    });
    const applied:Advice=await (await done).json();
    await expect(article).toContainText("96 BPM");
    expect(applies).toBe(1);
    expect(applied.conversation?.composition?.tempo).toBe(96);
    let release!:()=>void;
    const hold=new Promise<void>(resolve=>{release=resolve});
    let signal!:()=>void;
    const received=new Promise<void>(resolve=>{signal=resolve});
    await page.route("**/mix-coach?*",async route=>{
      const reply=await route.fetch();
      signal();
      await hold;
      await route.fulfill({response:reply});
    },{times:1});
    await input.fill("Tăng thêm 15 BPM");
    await input.press("Enter");
    await received;
    await ui.getByRole("button",{name:"Hủy",exact:true}).press("Enter");
    release();
    const restored=await ask("Hoàn tác");
    expect(restored.conversation?.composition).toEqual(base.conversation?.composition);
    await expect(article).not.toContainText("111 BPM");
    expect(errors).toEqual([]);
    await page.screenshot({path:info.outputPath("session.png")});
  });
}
