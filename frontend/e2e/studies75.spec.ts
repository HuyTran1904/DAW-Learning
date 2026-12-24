import {test} from "./server";
import {expect} from "@playwright/test";

for(const [style,label] of [["rnb","Pop R&B"],["trap","Trap"],["pop","Modern Pop"]]){
  test("PC four-bar review "+label+" @pc",async({page,server},info)=>{
    const ui=page.locator(".studies");
    async function open(){
      await page.goto(server.url+"/learn/song?style="+style);
      await page.getByLabel("Hồ sơ làm nhạc").fill("PC");
      await page.getByLabel("Tên bài").fill(style);
      await page.getByLabel("Dùng "+label+" cho bài mới").check();
      await page.getByRole("button",{name:"Tạo hoặc mở bài"}).click();
      await ui.locator("summary").click();
    }
    await open();
    await expect(ui.locator("a[download]")).toHaveCount(2);
    const [a,b]=await ui.locator("a[download]").evaluateAll(nodes=>nodes.map(n=>(n as HTMLAnchorElement).href.split(",")[1]));
    const file=(data:string)=>({name:"take.mid",mimeType:"audio/midi",buffer:Buffer.from(data,"base64")});
    await ui.getByLabel(/Tôi chọn mục tiêu/).check();
    async function send(slot:string,data:string){
      const pending=page.waitForResponse(r=>r.url().includes("/studies/")&&r.request().method()==="POST");
      await ui.getByLabel("Bản MIDI "+slot).setInputFiles(file(data));
      const response=await pending;
      expect(response.ok()).toBeTruthy();
      const report=await response.json();
      await expect(ui.locator(".measured")).toBeVisible();
      return report;
    }
    const first=await send("A",a);
    expect(first.findings.some((m:{a:number})=>m.a!==0)).toBeTruthy();
    await ui.getByLabel("Bản MIDI B").setInputFiles(file("AAAA"));
    await expect(ui.getByRole("status").first()).toContainText("Chưa đủ dữ liệu");
    await expect(ui.locator(".measured")).toBeVisible();
    expect(first.inference.calls).toBe(0);
    const live=process.env.DAW_LIVE==="1";
    if(live)await ui.getByLabel(/Dùng AI chấm/).check();
    const why=page.waitForResponse(r=>r.url().includes("why=true"));
    await ui.getByText("Tại sao?",{exact:true}).click();
    const guided=await (await why).json();
    console.log(JSON.stringify(guided.inference));
    expect(guided.findings).toEqual(first.findings);
    expect(guided.revision).toEqual(first.revision);
    await expect(ui.getByText(guided.advice,{exact:false})).toBeVisible();
    if(live){
      expect(guided.inference).toMatchObject({task:"review",status:"applied",applied_field:"priority_and_check",calls:1});
      expect(guided.inference.device).toContain("CPU 100%");
      await expect(ui.locator(".reviewSource")).toContainText("AI đã hỗ trợ");
    }
    const second=await send("B",b);
    console.log(JSON.stringify(second.inference));
    if(live){
      expect(second.inference.status).toEqual("applied");
      await ui.getByLabel(/Dùng AI chấm/).uncheck();
      const check=await send("B",b);
      expect(check.findings).toEqual(second.findings);
      expect(check.inference.calls).toBe(0);
    }
    expect(second.findings.every((m:{b:number})=>m.b===0)).toBeTruthy();
    await expect(ui.getByText(/Đã khớp bài này/)).toBeVisible();
    await ui.getByRole("button",{name:"Bản B",exact:true}).click();
    await ui.locator(".measured").getByRole("button",{name:"Dừng nghe",exact:true}).click();
    await ui.locator(".measured").screenshot({path:info.outputPath(style+".png")});
    await ui.getByText("Lưu số đo để ôn").click();
    await expect(ui.locator(".recall")).toContainText("(1)");
    await ui.getByText("Quay lại A").click();
    await expect(ui.getByText("Quay lại A")).toHaveCount(0);
    await open();
    await ui.locator(".recall summary").click();
    const download=page.waitForEvent("download");
    await ui.getByText("Sao lưu lịch ôn").click();
    const copy=await (await download).path();
    await ui.getByText("Xóa lịch ôn").click();
    await expect(ui.locator(".recall")).toHaveCount(0);
    await open();
    await expect(ui.getByLabel(/Tôi chọn mục tiêu/)).toBeVisible();
    await expect(ui.locator(".recall")).toHaveCount(0);
    await ui.getByLabel(/Phục hồi lịch ôn/).setInputFiles(copy);
    await expect(ui.locator(".recall")).toContainText("(1)");
    await ui.getByLabel(/Phục hồi lịch ôn/).setInputFiles(copy);
    await expect(ui.locator(".recall")).toContainText("(1)");
  });
}
