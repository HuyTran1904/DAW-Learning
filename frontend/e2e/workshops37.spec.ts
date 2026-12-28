import { expect } from "@playwright/test";
import { readFile } from "node:fs/promises";
import { test } from "./server";

for(const style of ["Pop R&B","Neo-Soul","Modern Pop","Trap","Pop Ballad"]){
  test("PC genre workshop from first lesson through project "+style+" @pc",async({page,server},info)=>{
    await page.goto(server.url+"/learn");
    await page.getByRole("link",{name:/Lộ trình theo dòng nhạc/}).click();
    const lab=page.getByRole("dialog",{name:"Lộ trình theo dòng nhạc"});
    const button=(name:string|RegExp)=>lab.getByRole("button",{name,exact:typeof name==="string"});
    await button(style).click();
    for(let i=1;i<=7;i++){
      await expect(lab.locator(".labBody > small:first-child")).toContainText("Bài "+i);
      await expect(lab.locator(".labBody > small:first-child")).toContainText(style);
      if(i===1){
        await button(/^Nghe A\/B/).click();
        await button("A · Bản đầu").click();
        const save=page.waitForEvent("download");
        await lab.getByText("Tải MIDI B").click();
        expect((await readFile(await (await save).path())).subarray(0,4).toString()).toBe("MThd");
        await button("Thử nghe giấu đáp án").click();
        await page.screenshot({path:info.outputPath("listen.png")});
      }
      if(i<7)await button("Bài sau").click();
    }
    await button("Cần tập lại").click();
    await expect(lab).toHaveCount(1);
    await button("Trở về Coach").click();
    await expect(page.locator("dialog.genreLab")).toHaveCount(0);
    await page.getByText(/Lịch ôn · 1 kỹ năng/).click();
    await page.getByRole("button",{name:/Ôn ngay ·/}).click();
    await expect(lab.locator(".labBody > small:first-child")).toContainText("Bài 7");
    await page.screenshot({path:info.outputPath("final.png")});
  });
}
