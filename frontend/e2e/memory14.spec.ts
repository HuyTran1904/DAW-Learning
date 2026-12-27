import { test } from "./server";
import { expect } from "@playwright/test";
for(const skill of ["timing","structure","dynamics"]){
  test("PC review "+skill+" @pc",async({page,server})=>{
    await page.goto(server.url+"/studio/analyze");
    const desk=page.locator(".mixCoach");
    await desk.getByText("Chọn bài tiếp theo từ sổ trên máy").press("Enter");
    const input=desk.getByLabel("Tên hồ sơ kèm mã nếu có");
    await input.fill("Lan #1");
    await desk.getByText(/Sổ luyện tập trên máy/).press("Enter");
    await desk.getByText("Bật lưu sổ").press("Enter");
    const toggle=desk.getByLabel("Gợi ý theo sổ luyện tập");
    await toggle.check();
    await desk.getByLabel("Mục tiêu tự chọn").selectOption(skill);
    const track=Buffer.from("00ff580404021808"+"0090"+(skill==="dynamics"?"2a64":"3c64")+
      "78803c00"+"00ff2f00","hex");
    const events=[...track.subarray(0,8)];
    const ch=skill==="dynamics"?9:0;
    for(let i=0;i<16;i++)events.push(0,144+ch,42,i%2?65:90,129,112,128+ch,42,0);
    events.push(0,255,47,0);
    const header=Buffer.from("4d546864000000060000000101e04d54726b00000000","hex");
    header.writeUInt32BE(events.length,18);
    await desk.getByLabel(/Tôi tự làm trên một đoạn/).check();
    await desk.getByLabel(/Đo và ghi vào sổ/).setInputFiles({name:"study.mid",mimeType:"audio/midi",buffer:Buffer.concat([header,Buffer.from(events)])});
    await expect(desk).toContainText("1 lượt tự làm khác nhau");
    await expect(desk.getByText(/Hẹn ôn/)).toHaveCount(2);
    await toggle.uncheck();
    await expect(desk.getByText(/Hẹn ôn/)).toHaveCount(0);
    await input.fill("Lan #2");
    await desk.getByText(/Sổ luyện tập trên máy/).press("Enter");
    await expect(desk.getByText("Bật lưu sổ")).toBeVisible();
  });
}
