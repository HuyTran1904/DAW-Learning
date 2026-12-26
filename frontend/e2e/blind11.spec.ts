import {test} from "./server";
import {expect} from "@playwright/test";
for(const [width,height] of [[1366,768],[1920,1080]]){
  test("PC blind clap and shared learning "+width+" @pc",async({page,server},info)=>{
    await page.setViewportSize({width,height});
    await page.goto(server.url+"/today");
    const main=page.locator("main");
    const cta=page.locator("a.action10");
    await expect(cta).toBeVisible();
    const href=await cta.getAttribute("href");
    await expect(main).not.toContainText(/150(\.0)? ms|ô 13|clap vào trễ/i);
    await page.screenshot({path:info.outputPath("today.png")});
    await page.getByRole("link",{name:"Tự kiểm bằng tai"}).click();
    await expect(page.getByRole("button",{name:"Đúng",exact:true})).toBeDisabled();
    expect(await main.ariaSnapshot()).not.toMatch(/150|ô 13|vào trễ/i);
    await page.getByRole("button",{name:"Nghe một vòng"}).press("Enter");
    const answer=page.getByRole("button",{name:"Trễ",exact:true});
    await expect(answer).toBeEnabled();
    await page.screenshot({path:info.outputPath("blind.png")});
    if(width===1920)await page.getByText("Xin gợi ý").click();
    await answer.press("Enter");
    await expect(page.getByRole("status").first()).toContainText("150 ms");
    expect(await page.evaluate(()=>Object.keys(localStorage).filter(k=>k.startsWith("clap.11.")))).toEqual(
      ["clap.11."+(width===1920?"assisted":"independent")]);
    await page.getByText("Mở lưới để sửa và nghe lại").click();
    await expect(page.getByLabel("Sang trái")).toBeVisible();
    await page.goto(server.url+"/learn");
    await expect(cta).toHaveAttribute("href",href!);
    await page.goto(server.url+"/profile");
    await expect(page.locator(".cloudSettings")).toBeVisible();
    await page.screenshot({path:info.outputPath("settings.png")});
    expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
  });
}
