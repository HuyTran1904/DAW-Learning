import { test } from "./server";
import { expect } from "@playwright/test";
import type { Advice } from "../src/models";

for(const [width,height] of [[1366,768],[1920,1080]]){
  test("FL chapter boundaries and evidence handoff "+width+" @pc",async({page,server},info)=>{
    await page.setViewportSize({width,height});
    await page.goto(server.url+"/studio/analyze");
    const ui=page.locator(".mixCoach");
    const input=ui.getByLabel("Câu hỏi cho Coach");
    const article=ui.locator("article");
    async function ask(text:string){
      const wait=page.waitForResponse(r=>r.url().includes("/mix-coach?")&&r.request().method()==="POST");
      await input.fill(text);
      await input.press("Enter");
      const r=await wait;
      expect(r.status()).toBe(200);
      const data:Advice=await r.json();
      expect(data.cloud?.calls??0).toBe(0);
      await expect(article).toContainText(data.summary);
      return data;
    }
    const solo=await ask("Hi-hat cần nhún mà em muốn snare đánh thẳng, chỉnh thế nào?");
    expect(solo.sources?.[0].id).toContain("fl-swing-mix:");
    await expect(article).toContainText("swingmix");
    const no=await ask("Chỉ có MIDI thì chấm chất lượng vocal của em được không?");
    expect(no.scope).toBe("missing");
    expect(no.sources).toHaveLength(0);
    await expect(article).toContainText("bản thu");
    await expect(article).not.toContainText("swingmix");
    if(process.env.DAW_AGENT12==="1"){
      const response=await ask("Muốn thử nhún cho shaker rồi kiểm đầu kick bị bass che thì bắt đầu ở đâu?");
      expect(response.summary).toContain("shaker");
      const panel=article.locator(".evidenceSteps");
      await panel.locator("summary").press("Enter");
      await expect(panel).toContainText("2/2");
      expect(response.trace12?.at(-1)?.next).toBe("finish");
      expect(response.sources?.map(s=>s.id.split(":")[0]).sort()).toEqual(["fl-swing-mix","trap-potila"]);
      await panel.scrollIntoViewIfNeeded();
      await page.screenshot({path:info.outputPath("evidence.png")});
      const missing=await ask("Chưa có bản thu, đo chính xác mức nén vocal giúp em");
      expect(missing.sources).toHaveLength(0);
      expect(missing.trace12).toHaveLength(0);
      await expect(panel).toHaveCount(0);
    }
  });
}
