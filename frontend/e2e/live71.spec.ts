import {test} from "./server";
import {expect} from "@playwright/test";

if(process.env.DAW_LIVE==="1") test("PC local lesson, contribution vs offline @pc",async({page,server},info)=>{
  await page.goto(server.url+"/studio/analyze");
  const ui=page.locator(".mixCoach");
  const input=ui.getByLabel("Câu hỏi cho Coach");
  const model="qwen3:4b-instruct-2507-q4_K_M";
  async function send(){
    await input.fill("Hợp âm D9 gồm những nốt gì?");
    const reply=page.waitForResponse(r=>r.url().includes("/mix-coach?")&&r.request().method()==="POST");
    await input.press("Enter");
    const a=await (await reply).json();
    console.log(JSON.stringify(a.inference));
    await expect(ui.locator("article")).toContainText(a.summary);
    return a;
  }
  const off=await send();
  expect(off.inference).toMatchObject({status:"off",calls:0});
  await expect(ui.locator(".inference")).toContainText("Ollama tắt");
  await ui.getByLabel("Dùng Ollama trên máy").check();
  await ui.getByRole("combobox",{name:"Mô hình",exact:true}).selectOption(model);
  await expect(ui.getByRole("combobox",{name:"Thiết bị",exact:true})).toHaveValue("cpu");
  const on=await send();
  expect(on.summary).toEqual(off.summary);
  if(process.env.DAW_DISABLE_LOCAL_MODEL==="1"){
    expect(on.inference).toMatchObject({status:"fallback",calls:0,valid:false});
    await expect(ui.locator(".inference")).toContainText("Đã quay về ngoại tuyến");
    expect(on.reflection).toBe(off.reflection);
  }else{
    expect(on.inference).toMatchObject({status:"applied",calls:1,valid:true,completed:true,received:model,applied_field:"reflection"});
    expect(on.inference.device).toContain("CPU 100%");
    expect(on.inference.digest).toMatch(/^[a-f0-9]{64}$/);
    expect(on.inference.output_tokens).toBeGreaterThan(0);
    await expect(ui.locator(".inference")).toContainText("AI đã hỗ trợ");
    expect(on.reflection).not.toBe(off.reflection);
    await expect(ui.getByText(on.reflection,{exact:true})).toBeVisible();
    console.log(JSON.stringify({source:on.sources[0].id,off:off.reflection,on:on.reflection}));
  }
  await ui.locator(".inference summary").click();
  await ui.locator("article").screenshot({path:info.outputPath("lesson.png")});
});
