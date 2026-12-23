import {test} from "./server";
import {expect} from "@playwright/test";

for (const [style,title] of [["Trap","Cụm hi-hat"],["R&B","Xếp bè"],["Modern Pop","Điểm vào hook"]]){
  test("Compare, loop, isolate and restore "+style+" @pc",async({page,server},info)=>{
    await page.goto(server.url+"/studio/analyze");
    const ui=page.locator(".mixCoach");
    const input=ui.getByLabel("Câu hỏi cho Coach");
    const button=(name:string)=>ui.getByRole("button",{name,exact:true});
    await input.fill("Viết vòng hợp âm "+style+" 4 ô Rê thứ 88 BPM");
    await input.press("Enter");
    await button(title).click();
    await expect(button("A · Gốc")).toBeVisible();
    await expect(ui.locator("a[download]")).toHaveCount(2);
    const slider=ui.getByLabel("Vị trí trong đoạn nghe");
    await slider.focus();
    await slider.press("End");
    await ui.getByLabel("Lặp ô đang nghe").check();
    await button("A · Gốc").click();
    await expect.poll(async()=>Number(await slider.inputValue())).toBeGreaterThan(8.1);
    await button("B · Biến thể").click();
    await expect(ui.getByRole("img",{name:"Dạng sóng B · Biến thể"})).toBeVisible();
    expect(Number(await slider.inputValue())).toBeGreaterThan(8.1);
    await button("Dừng nghe").click();
    await page.screenshot({path:info.outputPath("style.png")});
    await button("Nghe riêng lớp đang học").click();
    await button("Trở lại bản phối").click();
    await expect(button("Nghe riêng lớp đang học")).toBeVisible();
    await button("Nghe hòa âm").click();
    await expect(button("A · Ngân dài")).toBeVisible();
  });
}
