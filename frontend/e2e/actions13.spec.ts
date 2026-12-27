import { test } from "./server";
import { expect } from "@playwright/test";
import type { Advice } from "../src/models";

const prompts = [
  "Làm cách nào để rút ngắn nốt trong Piano roll?",
  "Cách thêm một pattern mới trong Channel Rack?",
  "Fruity Limiter dùng để chặn peak trên master như thế nào?",
  "Tôi muốn tăng dần âm lượng của hi-hat bằng velocity, làm thế nào?",
  "Hi-hat của mình quá chói, nên xử lý EQ thế nào?",
  "Mở Piano roll thế nào?",
  "Mute kênh trong FL Studio thế nào?",
  "Bàn phím MIDI không phát tiếng",
  "Thu giọng hát trong FL Studio thế nào?",
  "Reverb cho vocal R&B thế nào?",
  "LUFS là gì?",
  "Tôi không muốn dùng sidechain, còn cách nào để kick nổi trên bass không?"
];
const cues = ["mép phải","F4","CEIL","cao dần","cùng mức","F7","Mute","Enable","micro","DELAY","loudness","hạ nhẹ bass"];

for (const [width,height,zoom] of [[1366,768,1],[1920,1080,1.25]]) {
  test("PC actions and preview " + width + " @pc",async({page,server},info)=>{
    test.setTimeout(85000);
    await page.setViewportSize({width,height});
    await page.goto(server.url+"/studio/analyze");
    await page.evaluate(z=>document.documentElement.style.zoom=String(z),zoom);
    const ui=page.locator(".mixCoach"), article=ui.locator("article.auroraCoachReply");
    const input=ui.getByLabel("Câu hỏi cho Coach");
    async function ask(text:string,button=false){
      const pending=page.waitForResponse(r=>r.url().includes("/mix-coach?"));
      if(button) await ui.getByRole("button",{name:text,exact:true}).press("Enter");
      else {
        await input.fill(text);
        await input.press("Enter");
      }
      const response=await pending;
      expect(response.status()).toBe(200);
      const a:Advice=await response.json();
      await expect(article).toContainText(a.summary);
      expect(a.cloud?.calls??0).toBe(0);
      return a;
    }
    expect(await ui.locator(".microRow input").evaluateAll(items=>items.every(n=>n.getBoundingClientRect().width>8 &&
      n.getBoundingClientRect().right<=(n.closest(".microRow")?.getBoundingClientRect().right??0)+1))).toBe(true);
    for (const [i,prompt] of prompts.entries()){
      const a=await ask(prompt);
      await expect(article.locator(".firstAction")).toContainText(cues[i]);
      await expect(article).toContainText(a.verify);
      await expect(article).not.toContainText(/sidechain|Agent 12/i);
      expect(await article.evaluate(n=>n.scrollWidth-n.clientWidth)).toBeLessThanOrEqual(2);
      if(i===4) await page.screenshot({path:info.outputPath("eq.png")});
    }
    const paired=await ask("So số tầng trên Phaser với độ sâu của Fruity Chorus");
    const cards=article.getByRole("group",{name:"So sánh từng công cụ"}).locator(":scope > div");
    await expect(cards).toHaveCount(2);
    for(const [i,source] of (paired.sources??[]).entries()){
      const row=cards.nth(i);
      await expect(row.getByRole("link")).toHaveAttribute("href",source.url);
      for(const claim of paired.claims??[]){
        if(claim.evidence[0]===source.id) await expect(row).toContainText(claim.text);
      }
    }
    expect(await article.evaluate(n=>n.scrollWidth-n.clientWidth)).toBeLessThanOrEqual(2);
    await page.screenshot({path:info.outputPath("tools.png")});
    const denied=await ask("Không dùng Pitcher thì sao?");
    expect(denied.scope).toBe("missing");
    await expect(article.locator(".firstAction")).toContainText("công cụ khác");
    const force=await ask("Chỉnh lực từng nốt trống trong Piano roll");
    if(process.env.DAW_GRAPH12==="1"){
      expect(force.practice13?.id).toBe("F04.02");
      await expect(article.getByRole("link",{name:/Tự luyện · Dùng lực đánh/})).toHaveAttribute("href","/learn/self/F04.02");
    } else expect(force.practice13).toBeFalsy();
    const base=await ask("Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM");
    expect((await ask("Tăng lên 100 BPM có nhanh quá không?")).conversation).toEqual(base.conversation);
    const prompt="Cho mình nghe thử ở 98 BPM";
    const demo=await ask(prompt);
    expect(demo.conversation).toEqual(base.conversation);
    expect(demo.preview_revision).toBeTruthy();
    expect((await ask("Bỏ bản thử",true)).conversation).toEqual(base.conversation);
    await ask(prompt);
    const applied=await ask("Áp dụng bản thử",true);
    expect(applied.conversation?.composition?.tempo).toBe(98);
    expect((await ask("Hoàn tác thay đổi",true)).conversation?.composition).toEqual(base.conversation?.composition);
    await page.screenshot({path:info.outputPath("undo.png")});
  });
}
