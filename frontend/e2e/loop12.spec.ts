import { test } from "./server";
import { expect } from "@playwright/test";
import type {Report75} from "../src/models";

for(const [width,height] of [[1366,768],[1920,1080]]){
  test("PC hear, fix, retry independently and resume "+width+" @pc",async({page,server},info)=>{
    test.setTimeout(60000);
    await page.setViewportSize({width,height});
    await page.goto(server.url+"/today");
    const next=page.locator("a.action10");
    await expect(next).toBeVisible();
    const target=await next.getAttribute("href");
    await next.press("Enter");
    await expect(page).toHaveURL(server.url+target);
    await page.goto(server.url+"/learn");
    await expect(next).toHaveAttribute("href",target!);
    await page.goto(server.url+"/today");
    await page.getByRole("link",{name:"Tự kiểm bằng tai"}).press("Enter");
    await page.getByRole("button",{name:"Nghe một vòng"}).press("Enter");
    const late=page.getByRole("button",{name:"Trễ",exact:true});
    await expect(late).toBeEnabled();
    await late.press("Enter");
    await expect(page.getByRole("status").first()).toContainText("150 ms");
    const ui=page.locator(".studies");
    async function open(){
      await page.goto(server.url+"/learn/song?style=pop");
      await page.getByLabel("Hồ sơ làm nhạc").fill("Thực hành PC");
      await page.getByLabel("Tên bài").fill("Điểm vào");
      await page.getByLabel("Dùng Modern Pop cho bài mới").check();
      await page.getByRole("button",{name:"Tạo hoặc mở bài"}).press("Enter");
      await ui.locator(":scope > summary").press("Enter");
    }
    await open();
    const anchors=ui.locator("a[download]");
    await expect(anchors).toHaveCount(2);
    const [a,b]=await anchors.evaluateAll(nodes=>nodes.map(n=>(n as HTMLAnchorElement).href.split(",")[1]));
    const confirm=ui.getByLabel(/Tôi chọn mục tiêu/);
    await confirm.check();
    async function send(slot:string,data:string){
      const pending=page.waitForResponse(r=>r.url().includes("/studies/")&&r.request().method()==="POST");
      await ui.getByLabel("Bản MIDI "+slot).setInputFiles({name:"take.mid",mimeType:"audio/midi",buffer:Buffer.from(data,"base64")});
      const response=await pending;
      expect(response.ok()).toBeTruthy();
      expect(response.request().headers()["x-coach-action"]).toBeUndefined();
      const result:Report75=await response.json();
      expect(result.inference?.calls).toBe(0);
      await expect(ui.locator(".measured")).toBeVisible();
      return result;
    }
    const first=await send("A",a);
    expect(first.findings.every(r=>r.b===null)).toBeTruthy();
    const pair=await send("B",b);
    expect(pair.findings.filter(r=>r.a!==r.b).map(r=>r.direction)).toEqual(["closer"]);
    if(process.env.DAW_AGENT12==="1"){
      const details=ui.locator(".evidenceSteps");
      await details.locator("summary").press("Enter");
      await expect(details).toContainText("Đọc số đo");
      await details.locator("summary").press("Enter");
    }
    const measured=ui.locator(".measured");
    for(const name of ["Bản A","Bản B"]){
      await measured.getByRole("button",{name,exact:true}).press("Enter");
      await measured.getByRole("button",{name:"Dừng nghe",exact:true}).press("Enter");
    }
    await expect(measured).toContainText("Cân mức nghe");
    for(let i=0;i<2;i++)await ui.getByText("Lưu số đo để ôn").click();
    await expect(ui.locator(".recall")).toContainText("(1)");
    await ui.getByRole("button",{name:"Tự làm lại không xem mẫu"}).press("Enter");
    await expect(ui.getByRole("heading",{name:"Tự làm lại từ trí nhớ"})).toBeFocused();
    await expect(anchors).toHaveCount(0);
    await expect(ui).not.toContainText("nửa sau phách 2");
    await expect(ui.locator(".recall")).toHaveCount(0);
    await expect(measured).toHaveCount(0);
    await expect(confirm).not.toBeChecked();
    await ui.locator(".practice12").scrollIntoViewIfNeeded();
    await page.screenshot({path:info.outputPath("independent.png")});
    await confirm.check();
    const again=await send("A",b);
    expect(again.findings.every(r=>r.a===0 && r.b===null)).toBeTruthy();
    await server.restart();
    await open();
    await expect(ui.locator(".recall")).toContainText("(1)");
    await expect(measured).toHaveCount(0);
    await page.goto(server.url+"/today");
    await expect(next).toHaveAttribute("href",target!);
  });
}
