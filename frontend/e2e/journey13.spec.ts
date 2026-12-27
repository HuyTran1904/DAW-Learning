import {test} from "./server";
import {expect} from "@playwright/test";
import {execFileSync} from "node:child_process";
import type {Advice,Report75} from "../src/models";

const cases=[
  ["voices","rnb","Cách xếp bè hợp âm R&B?","rb-voicing","nốt cọ"],
  ["hats","trap","Hi-hat chỉnh velocity mạnh dần thế nào?","fl-velocity","Velocity"],
  ["hook","pop","Hook có phải phần nghe to nhất điệp khúc không?","pop-verse","Cân mức"]
];
for(const [kind,style,question,source,cue] of cases){
  test("PC 13 full study "+kind+" @pc",async({page,server},info)=>{
    test.setTimeout(65000);
    const [a,b,c]:string[]=JSON.parse(execFileSync(process.platform==="win32"?".venv/Scripts/python.exe":".venv/bin/python",
      ["-c",`from tools.teaching12 import sample
import base64,json
offsets={"voices":[(7,0),(0,5),(2,)],"hats":[(-19,),(0,),(15,)],"hook":[(120,),(0,),(-45,)]}
print(json.dumps([base64.b64encode(sample("${kind}",i)).decode() for i in offsets["${kind}"]]))`],
      {cwd:process.env.DAW_TEST_ROOT||"..",encoding:"utf8"}));
    await page.setViewportSize(kind==="hats"?{width:1920,height:1080}:{width:1366,height:768});
    await page.goto(server.url+"/today");
    for(const tab of ["learn","studio"]){
      const item=page.locator('nav a[href="/'+tab+'"]').first();
      await item.focus();
      await expect(item).toBeFocused();
      await page.keyboard.press("Enter");
      await expect(page).toHaveURL(server.url+"/"+tab);
      // History can change before the route layout effect moves keyboard focus.
      await expect(item).toHaveAttribute("aria-current","page");
      await expect(page.locator("main").first()).toBeFocused();
    }
    await page.getByRole("link",{name:"AI Coach · Phân tích bài của tôi"}).press("Enter");
    if(kind==="hats")await page.evaluate(()=>document.documentElement.style.zoom="1.25");
    const input=page.getByLabel("Câu hỏi cho Coach");
    await input.fill(question);
    const pending=page.waitForResponse(r=>r.url().includes("/mix-coach?"));
    await input.press("Enter");
    const answer:Advice=await (await pending).json();
    expect(answer.sources?.[0]?.id.split(":")[0]).toBe(source);
    expect(answer.cloud?.calls??0).toBe(0);
    const link=page.locator(".studyLink");
    await expect(link).toHaveAttribute("href","/learn/song?style="+style);
    await link.focus();
    await expect(link).toBeFocused();
    await link.press("Enter");
    const url=server.url+"/learn/song?style="+style;
    await expect(page).toHaveURL(url);
    const ui=page.locator(".studies"), memory=ui.locator(".memory13");
    async function open(){
      await page.getByLabel("Hồ sơ làm nhạc").fill("Ôn sau buổi học");
      await page.getByLabel("Tên bài").fill("Tự nghe lại");
      await page.getByLabel(/Dùng .* cho bài mới/).check();
      await page.getByRole("button",{name:"Tạo hoặc mở bài"}).press("Enter");
      await ui.locator(":scope > summary").press("Enter");
    }
    await open();
    await expect(ui).toContainText(cue);
    const left=ui.getByLabel("Bản MIDI A"),right=ui.getByLabel("Bản MIDI B");
    const confirm=ui.getByLabel(/Tôi chọn mục tiêu/);
    const file=(data:string)=>({name:"take.mid",mimeType:"audio/midi",buffer:Buffer.from(data,"base64")});
    await expect(left).toBeDisabled();
    await confirm.check();
    await expect(right).toBeDisabled();
    const response=()=>page.waitForResponse(r=>r.url().includes("/studies/")&&r.request().method()==="POST");
    await page.route("**/studies/*?size=**",route=>route.abort(),{times:1});
    await left.setInputFiles(file(a));
    const retry=ui.getByText("Thử lại bản MIDI trên máy");
    await expect(retry).toBeVisible();
    const first=response();
    await retry.press("Enter");
    const res=await first;
    expect(res.request().headers()["x-coach-action"]).toBeUndefined();
    const firstReport:Report75=await res.json();
    expect(firstReport.findings.every(r=>r.b===null)).toBe(true);
    await expect(ui.locator(".measured")).toContainText("Chưa có B");
    const pair=response();
    await right.setInputFiles(file(b));
    const result:Report75=await (await pair).json();
    expect(result.kind).toBe(kind);
    expect(result.findings.some(r=>r.direction==="closer")).toBe(true);
    expect(result.findings.some(r=>r.direction==="farther")).toBe(kind==="voices");
    const selected=result.findings.find(r=>r.id===result.priority)!;
    await expect(ui.locator(".measured")).toContainText("A "+selected.a+" → B "+selected.b+" "+selected.unit);
    const why=ui.getByRole("button",{name:"Vì sao ở đây?"});
    await page.route("**/studies/*?**selected=**",route=>{
      const url=new URL(route.request().url());
      url.searchParams.set("revision",firstReport.revision);
      return route.continue({url:url.toString()});
    },{times:1});
    const stale=response();
    await why.press("Enter");
    expect((await stale).status()).toBe(409);
    await expect(ui).toContainText("Không xác nhận được vị trí");
    const fresh=response();
    await why.press("Enter");
    expect((await (await fresh).json()).revision).toBe(result.revision);
    const choose=ui.getByRole("button",{name:"Tự làm lại không xem mẫu"});
    await choose.scrollIntoViewIfNeeded();
    expect(await ui.evaluate(n=>n.scrollWidth-n.clientWidth)).toBeLessThanOrEqual(2);
    await page.screenshot({path:info.outputPath(kind+"-pair.png")});
    await choose.press("Enter");
    await expect(ui.getByRole("heading",{name:"Tự làm lại từ trí nhớ"})).toBeFocused();
    await expect(ui.locator(".measured,a[download],.memory13")).toHaveCount(0);
    await confirm.check();
    const again=response();
    await left.setInputFiles(file(c));
    const last:Report75=await (await again).json();
    expect(last.performance).not.toBe(result.performance);
    await memory.locator(":scope > summary").press("Enter");
    await memory.getByText("Bật lưu sổ").press("Enter");
    await memory.getByLabel("Gợi ý theo sổ luyện tập").check();
    await expect(memory.getByText("Ghi lượt A vào sổ")).toBeEnabled();
    await memory.getByText("Ghi lượt A vào sổ").press("Enter");
    await expect(memory).toContainText("1 lượt tự làm");
    await server.restart();
    await page.clock.setFixedTime(new Date(Date.now()+49*3600000));
    await page.goto(url);
    await open();
    await memory.locator(":scope > summary").press("Enter");
    await expect(memory).toContainText("Đến hạn ôn");
    await expect(memory).toContainText("Hẹn ôn");
    await memory.scrollIntoViewIfNeeded();
    await page.screenshot({path:info.outputPath(kind+"-recall.png")});
  });
}


test("PC 13 reopen the local library after a failed initial read @pc",async({page,server})=>{
  await page.route("**/api/v1/home",route=>route.abort());
  await page.goto(server.url+"/today");
  const retry=page.getByRole("button",{name:"Không mở được thư viện · Thử lại"});
  await expect(retry).toBeVisible();
  await page.unroute("**/api/v1/home");
  const ready=page.waitForResponse(r=>r.url().endsWith("/api/v1/home")&&r.ok());
  await retry.press("Enter");
  await ready;
  await expect(page.locator('nav a[href="/learn"]').first()).toBeVisible();
  await expect(retry).toHaveCount(0);
});
