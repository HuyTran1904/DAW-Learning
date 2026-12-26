import {test} from "./server";
import {expect} from "@playwright/test";

test("PC undo an atomic change, no stale playback or state across reload @pc",async({page,server})=>{
  await page.goto(server.url+"/studio/analyze");
  const ui=page.locator(".mixCoach");
  const input=ui.getByLabel("Câu hỏi cho Coach");
  async function send(text:string){
    await input.fill(text);
    const reply=page.waitForResponse(r=>r.url().includes("/mix-coach?")&&r.request().method()==="POST");
    await input.press("Enter");
    const a=await (await reply).json();
    await expect(ui.locator("article")).toContainText(a.summary);
    return a;
  }
  await send("Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM");
  const a=await send("Giữ tempo, đổi sang Trap rồi cho nghe");
  expect(a.clips.every((c:{revision:string})=>c.revision===a.conversation.revision)).toBeTruthy();
  await expect(ui.locator("a[download]")).toHaveCount(2);
  await ui.getByRole("button",{name:"Hoàn tác thay đổi"}).click();
  await expect(ui.locator("article")).toContainText("Đã hoàn tác");
  await expect(ui.locator("article")).toContainText("R&B");
  await expect(ui.locator("a[download]")).toHaveCount(0);
  await page.reload();
  const b=await send("Hoàn tác");
  expect(b.conversation).toBeFalsy();
  expect(b.clips).toHaveLength(0);
});
