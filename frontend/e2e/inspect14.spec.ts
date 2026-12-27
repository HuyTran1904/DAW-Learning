import { test } from "./server";
import { expect } from "@playwright/test";

function calibration(gain:number){
  const b=Buffer.alloc(44+96000);
  b.write("RIFF");b.writeUInt32LE(b.length-8,4);b.write("WAVEfmt ",8);
  b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);
  b.writeUInt32LE(48000,24);b.writeUInt32LE(96000,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);
  b.write("data",36);b.writeUInt32LE(96000,40);
  for(let i=0;i<48000;i++)b.writeInt16LE(gain*Math.round(4000*Math.sin(i*Math.PI/60)),44+2*i);
  return {name:"test.wav",mimeType:"audio/wav",buffer:b};
}
for(const [width,height,zoom] of [[1366,768,1],[1536,864,1.25],[1920,1080,1]]) {
  test("PC inspection "+width+" @pc",async({page,server},info)=>{
    const errors:string[]=[];
    page.on("pageerror",e=>errors.push(e.message));
    await page.setViewportSize({width,height});
    await page.goto(server.url+"/studio/analyze");
    await page.evaluate(z=>document.documentElement.style.zoom=String(z),zoom);
    const input=page.getByLabel("Câu hỏi cho Coach");
    await input.fill("Tôi cần nghe đoạn nào?");
    const ui=page.locator(".inspection14");
    await ui.locator(":scope > summary").press("Enter");
    await ui.getByLabel("Nguồn A").setInputFiles(calibration(2));
    await ui.getByText("Đo A",{exact:true}).press("Enter");
    await ui.getByLabel("Bản sửa B").setInputFiles(calibration(1));
    await ui.getByLabel(/Cùng dự án/).check();
    await ui.getByText("So A với B").press("Enter");
    await expect(ui).toContainText("-6.0206");
    await expect(ui).toContainText("trùng sau cân mức");
    await ui.getByLabel("Cân RMS khi nghe").check();
    for(const name of ["A","B","A"]){
      await ui.getByRole("button",{name:name+" · Gốc"}).press("Enter");
      await expect(ui.getByRole("status")).toContainText("Đang nghe "+name);
    }
    await ui.getByText("Hai dạng sóng",{exact:false}).scrollIntoViewIfNeeded();
    await page.screenshot({path:info.outputPath("evidence.png")});
    expect(await ui.evaluate(e=>e.scrollWidth-e.clientWidth)).toBeLessThan(3);
    await ui.getByLabel(/Bạn đổi gì/).fill("B giảm gain, nghe lại sau cân RMS.");
    await ui.getByText("Tự thử đoạn C").press("Enter");
    await ui.getByLabel("Đoạn C").setInputFiles({...calibration(1),name:"wrong.bin"});
    await ui.getByText("Đo C").press("Enter");
    await expect(ui).toContainText("Kiểm tra định dạng");
    await ui.getByLabel("Đoạn C").setInputFiles(calibration(1));
    await ui.getByText("Đo C").press("Enter");
    await expect(ui).toContainText("trùng A hoặc B");
    await ui.getByLabel("Đoạn C").setInputFiles(calibration(3));
    await ui.getByText("Đo C").press("Enter");
    await expect(ui.getByRole("button",{name:"C · Gốc"})).toBeVisible();
    await expect(input).toHaveValue("Tôi cần nghe đoạn nào?");
    expect(errors).toEqual([]);
  });
}
