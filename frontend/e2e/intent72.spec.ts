import {test} from "./server";
import {expect} from "@playwright/test";

test("PC reserved instructions and contextual solo @pc",async({page,server})=>{
  await page.goto(server.url+"/studio/analyze");
  const ui=page.locator(".mixCoach");
  const input=ui.getByLabel("Câu hỏi cho Coach");
  const live=process.env.DAW_LIVE==="1";
  if(live){
    await ui.getByLabel("Dùng Ollama trên máy").check();
    await ui.getByRole("combobox",{name:"Mô hình",exact:true}).selectOption("qwen3:4b-instruct-2507-q4_K_M");
  }
  async function send(text:string){
    await input.fill(text);
    const reply=page.waitForResponse(r=>r.url().includes("/mix-coach?")&&r.request().method()==="POST");
    await input.press("Enter");
    const a=await (await reply).json();
    await expect(ui.locator("article")).toContainText(a.summary);
    return a;
  }
  const a=await send("Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM");
  expect(a.inference.calls).toBe(0);
  const b=await send("Kể mình nghe vì sao chọn vòng này");
  expect(b.clips).toHaveLength(0);
  expect(b.conversation).toEqual(a.conversation);
  console.log(JSON.stringify(b.inference));
  if(live){
    expect(b.inference).toMatchObject({task:"intent",calls:1,status:"applied",choice:"explain",applied_field:"routing"});
    await expect(ui.locator("article")).toContainText("AI đọc yêu cầu · Giải thích");
  }else expect(b.inference.calls).toBe(0);
  expect((await send("Bạn An nói “tăng 8 BPM”, ý là sao?")).conversation).toEqual(a.conversation);
  expect((await send("Cho nghe riêng")).scope).toBe("missing");
  await send("Nghe cách phối 2");
  expect(await send("Cho nghe riêng")).toMatchObject({style_solo:true,style_focus:2});
});
