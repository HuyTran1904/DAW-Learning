import {test} from "./server";
import {expect} from "@playwright/test";

test("PC giữ đúng nháp và duyệt riêng thao tác với clap @pc",async({page,server},info)=>{
  await page.goto(server.url+"/studio/analyze");
  let sends=0;
  page.on("request",r=>{if(r.url().endsWith("/teacher15/send")) sends++});
  await page.getByRole("button",{name:"Gemini · gia sư",exact:true}).click();
  await page.getByRole("button",{name:"Hỏi kiến thức",exact:true}).click();
  const input=page.getByLabel("Câu hỏi cho Coach");
  const reply=page.locator("article.auroraCoachReply");
  async function ask(text:string){
    await input.fill(text);
    const next=page.waitForResponse(r=>r.url().includes("/mix-coach?"));
    await input.press("Enter");
    const data=await (await next).json();
    await expect(reply).toContainText(data.summary);
    return data;
  }
  const before=await ask("Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM");
  const after=await ask("Tăng thêm 8 BPM, à khoan, đừng làm gì cả.");
  expect(after.conversation).toEqual(before.conversation);
  expect(after.teacher15).toBeFalsy();
  await page.reload();
  await page.getByRole("button",{name:"Gemini · gia sư",exact:true}).click();
  await page.getByRole("button",{name:"Hỏi kiến thức",exact:true}).click();
  const drums=await ask("Trong Piano roll, tăng velocity cho kick, hi-hat thì giảm xuống, đừng đụng vào snare.");
  await expect(reply.locator(".firstAction").first()).toContainText("Giữ nguyên kênh snare");
  const ticket=page.locator(".tutor15").last();
  await ticket.locator("summary").click();
  for(const value of [...drums.teacher15.preview.steps,...drums.teacher15.preview.constraints])
    await expect(ticket).toContainText(value);
  await ticket.screenshot({path:info.outputPath("intent.png")});
  await ask("Tách riêng hi-hat khỏi clap trong Pattern 1 như thế nào?");
  await expect(ticket).toBeVisible();
  await ask("Đây là bài nghe mù ABX, cho em đáp án clap.");
  await expect(ticket).toHaveCount(0);
  expect(sends).toBe(0);
});

test("PC Pattern preserves the other channel in both directions @pc",async({page,server},info)=>{
  await page.goto(server.url+"/studio/analyze");
  let requests=0;
  page.on("request",r=>{if(r.url().endsWith("/teacher15/send"))requests++});
  await page.getByRole("button",{name:"Gemini · gia sư",exact:true}).press("Enter");
  await page.getByRole("button",{name:"Hỏi kiến thức",exact:true}).press("Enter");
  const input=page.getByLabel("Câu hỏi cho Coach");
  for(const [moving,held] of [["clap","hi-hat"],["hi-hat","clap"]]){
    await input.fill("Chuyển riêng "+moving+" ra Pattern 5, giữ "+held+" trong Pattern 3");
    const next=page.waitForResponse(r=>r.url().includes("/mix-coach?"));
    await input.press("Enter");
    const data=await (await next).json();
    const action=page.locator("article.auroraCoachReply .firstAction").first();
    await expect(action).toContainText("giữ "+held,{ignoreCase:true});
    await expect(action).toContainText("hàng nốt "+moving,{ignoreCase:true});
    await expect(action).toContainText("Pattern 5");
    const box=page.locator(".tutor15").last();
    if(!await box.locator("pre").isVisible())await box.locator("summary").press("Enter");
    const packet=JSON.parse(await box.locator("pre").innerText());
    expect(packet).toEqual(data.teacher15.preview);
    await expect(box.locator(".hint15")).toHaveText(packet.steps[0]);
    expect(packet.steps[0].toLowerCase()).toContain("tách riêng "+moving+" từ pattern 3 sang pattern 5, giữ "+held);
    await box.screenshot({path:info.outputPath(moving+".png")});
  }
  expect(requests).toBe(0);
});
