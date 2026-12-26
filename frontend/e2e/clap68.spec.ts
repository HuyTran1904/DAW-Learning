import {test} from "./server";
import {expect} from "@playwright/test";

function take(delay:number){
  const body=[0,255,81,3,7,161,32,0,255,88,4,4,2,24,8];
  const tick=(dt:number)=>body.push(...(dt<128?[dt]:[128+(dt>>7),dt&127]));
  let time=0;
  for(let i=0;i<16;i++){
    const at=480+i*960+(i===4?delay:0);
    tick(at-time);body.push(153,39,90,60,137,39,0);time=at+60;
  }
  tick(15360-time);body.push(255,47,0);
  return {name:"clap.mid",mimeType:"audio/midi",buffer:Buffer.from([77,84,104,100,0,0,0,6,0,0,0,1,1,224,77,84,114,107,0,0,0,body.length,...body])};
}

for (const [style,label] of [["rnb","Pop R&B"],["trap","Trap"],["pop","Modern Pop"]]){
  test("Eight bars through B and recall "+label+" @pc",async({page,server},info)=>{
    const ui=page.locator(".clapLab");
    async function open(){
      await page.goto(server.url+"/learn/song?style="+style);
      await page.getByLabel("Hồ sơ làm nhạc").fill("PC");
      await page.getByLabel("Tên bài").fill(style);
      await page.getByLabel("Dùng "+label+" cho bài mới").check();
      await page.getByRole("button",{name:"Tạo hoặc mở bài"}).click();
      await ui.getByText("Làm đoạn "+label+" 8 ô",{exact:false}).click();
    }
    await open();
    await ui.getByRole("button",{name:"Nghe mẫu"}).click();
    await ui.getByLabel("Nộp MIDI A").setInputFiles(take(48));
    await expect(ui.locator("h3")).toContainText("+50 ms");
    await ui.getByRole("button",{name:/Đồng ý lưu/}).click();
    await expect(ui).toContainText("Đã lưu số đo");
    await page.reload();
    await open();
    await ui.getByLabel("Nộp MIDI B").setInputFiles({name:"oops.mid",mimeType:"audio/midi",buffer:Buffer.from("oops")});
    await expect(ui).toContainText("Không đọc được MIDI");
    await expect(ui.locator("h3")).toContainText("+50 ms");
    await ui.getByLabel("Nộp MIDI B").setInputFiles(take(12));
    await expect(ui.locator("h3")).toContainText("37.5 ms");
    await ui.getByRole("button",{name:"B · Sửa lại"}).click();
    await ui.getByRole("button",{name:/Đồng ý lưu/}).click();
    await expect(ui).toContainText("Đã lưu số đo");
    await server.restart();
    await page.reload();
    await open();
    await expect(ui).toContainText("37.5 ms");
    await ui.locator("h3").scrollIntoViewIfNeeded();
    await page.screenshot({path:info.outputPath("clap.png")});
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBeTruthy();
    await ui.getByRole("button",{name:/Thu hồi/}).click();
    await expect(ui).toContainText("Đã xóa số đo");
    await expect(ui.getByLabel("Nộp MIDI B")).toHaveCount(0);
  });
}
