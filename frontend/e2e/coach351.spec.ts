import { expect } from "@playwright/test";
import { test } from "./server";
import { readFileSync } from "node:fs";

const questions: string[] = JSON.parse(readFileSync("../tests/requests351.json","utf8"));
const expected = [/Rê thứ/i,/8 ô/,/Đô thứ/,/thông báo/i,/thư mục/i,/Playlist/,/bỏ chọn/i,/thời gian/i,/MIDI/,/đuôi/,/dự án/i,/thu đúp/i];

test("PC rejects a late meter without storing a score @pc", async ({page,server})=>{
  await page.goto(server.url+"/studio/analyze");
  const ui = page.locator(".mixCoach");
  await ui.getByText(/Nộp bài · MIDI/).click();
  await ui.getByLabel("Bài MIDI").setInputFiles({name:"change.mid",mimeType:"audio/midi",
    buffer: Buffer.from("4d546864000000060000000101e04d54726b0000005300902464308024408330902464308024408330902464308024408330902464308024408330ff580403021808009024643080244083309024643080244083309024643080244083309024643080244000ff2f00","hex")});
  const reply=page.waitForResponse(r=>r.url().includes("/studio-review?"));
  await ui.getByText("Kiểm tra bài",{exact:true}).click();
  expect((await reply).status()).toBe(422);
  await expect(ui).toContainText("Chia tệp");
  await expect(ui.locator(".coachRows")).toHaveCount(0);
  await expect(ui.getByRole("button",{name:/Lưu lần đo/})).toHaveCount(0);
});

for (const [width,height] of [[1280,720],[1366,768],[1440,900],[1536,864],[1920,1080]]) {
  test("PC reply visible immediately "+width+" @pc",async({page,server},info)=>{
    await page.setViewportSize({width,height});
    await page.emulateMedia({reducedMotion:"reduce"});
    await page.goto(server.url+"/studio/analyze");
    const ui=page.locator(".mixCoach");
    const input=ui.getByLabel("Câu hỏi cho Coach");
    for (const [i,q] of ["Hợp âm D9 gồm những nốt gì?",questions[0],questions[8]].entries()){
      await input.fill(q);
      if (i===0) await ui.getByRole("button",{name:"Hỏi Coach",exact:true}).click();
      else await input.press("Enter");
      const article=ui.locator("article");
      await article.waitFor();
      const position=await article.evaluate(el=>{
        const heading=el.querySelector("h3")!;
        const action=el.querySelector(".firstAction")??heading;
        const a=heading.getBoundingClientRect(), b=action.getBoundingClientRect();
        const clear=[heading,action].every(n=>{
          const r=n.getBoundingClientRect();
          return n.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2));
        });
        return {top:a.top,bottom:b.bottom,clear};
      });
      await page.screenshot({path:info.outputPath("reply-"+i+".png")});
      expect(position.top).toBeGreaterThanOrEqual(0);
      expect(position.bottom).toBeLessThanOrEqual(height);
      expect(position.clear).toBeTruthy();
      await expect(article.locator(".firstAction")).toBeVisible();
      if (i>0) await expect(input).toBeFocused();
    }
  });
}

test("PC asks all twelve studio requests @pc",async({page,server},info)=>{
  await page.goto(server.url+"/studio/analyze");
  const ui=page.locator(".mixCoach"), input=ui.getByLabel("Câu hỏi cho Coach");
  for (const [i,question] of questions.entries()){
    await input.fill(question);
    await input.press("Enter");
    const article=ui.locator("article");
    await article.waitFor();
    await article.screenshot({path:info.outputPath("request-"+(i+1)+".png")});
    expect.soft(await article.innerText(),question).toMatch(expected[i]);
  }
});

test("PC ignores late answers and shows the failed request without stealing focus @pc",async({page,server},info)=>{
  await page.goto(server.url+"/studio/analyze");
  const ui=page.locator(".mixCoach"), input=ui.getByLabel("Câu hỏi cho Coach");
  const route="**/api/v1/mix-coach?*";
  let release!:()=>void;
  const blocked=new Promise<void>(resolve=>{release=resolve});
  await page.route(route,async r=>{const response=await r.fetch();await blocked;await r.fulfill({response})},{times:1});
  await input.fill(questions[0]);
  const started=page.waitForRequest(route);
  await input.press("Enter");
  await started;
  await input.fill(questions[6]);
  release();
  await expect(input).toBeFocused();
  await input.press("Enter");
  await expect(ui.locator("article h3")).toContainText("Bỏ chọn");
  await expect(input).toHaveValue(questions[6]);
  await page.route(route,r=>r.fulfill({status:503,body:""}),{times:1});
  await input.fill(questions[0]);
  await input.press("Enter");
  const message=ui.getByRole("status").filter({hasText:"Chưa nhận được phản hồi"});
  await expect(message).toBeInViewport();
  await expect(input).toBeFocused();
  await expect(ui.locator("article")).toHaveCount(0);
  await page.screenshot({path:info.outputPath("retry.png")});
});
