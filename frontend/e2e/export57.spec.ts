import {expect} from "@playwright/test";
import {readFile} from "node:fs/promises";
import {join} from "node:path";
import {test} from "./server";

// Opt in with two private factory renders. No synthetic substitute in CI.
const root=process.env.DAW_FACTORY_RENDER;
const silent=process.env.DAW_FACTORY_SILENT;
if(root && silent) test("PC signed PCM peak and silent FL Studio render @pc",async({page,server},info)=>{
  await page.setViewportSize({width:1366,height:768});
  await page.route("**/*",route=>new URL(route.request().url()).origin===server.url ? route.continue():route.abort());
  await page.goto(server.url+"/studio/analyze");
  const coach=page.locator(".mixCoach");
  const question=coach.getByLabel("Câu hỏi cho Coach");
  for(const [folder,label] of [[root,"signal"],[silent,"silent"]] as const){
    const file=join(folder,"flkeys.wav");
    const bytes=await readFile(file);
    const data=bytes.indexOf("data",12);
    expect(data).toBeGreaterThan(0);
    const end=data+8+bytes.readUInt32LE(data+4);
    let peak=0;
    for(let i=data+8;i<end;i+=2)peak=Math.max(peak,Math.abs(bytes.readInt16LE(i)));
    expect(peak>0).toBe(label==="signal");
    await page.getByLabel("Chọn âm thanh").setInputFiles({name:label+".wav",mimeType:"audio/wav",buffer:bytes});
    await question.fill("Đo đỉnh mẫu file này");
    const response=page.waitForResponse(r=>r.url().includes("/api/v1/mix-coach?"));
    await question.press("Enter");
    const reply=await response;
    expect(reply.ok()).toBe(true);
    const result=await reply.json();
    expect(result.observations[0].value).toBeCloseTo(peak ? 20*Math.log10(peak/32768):0,5);
    const article=coach.locator("article");
    await expect(article).toContainText(label==="signal"?"Giữ nguyên gain":"im lặng");
    await article.locator("summary").filter({hasText:"Số đo trên tệp"}).click();
    await article.screenshot({path:info.outputPath(label+".png")});
  }
});
