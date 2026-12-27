import {test} from "./server";
import {expect} from "@playwright/test";
test("PC curriculum question to local practice @pc",async({page,server},info)=>{
  await page.setViewportSize({width:1366,height:768});
  await page.goto(server.url+"/learn/self");
  const field=page.getByLabel("Tìm theo mục tiêu");
  const pending=page.waitForResponse(r=>r.url().endsWith("/self/practice"));
  await field.fill("Nghe click ở tai nghe khi bấm Play trong FL Studio");
  const rows=await (await pending).json();
  if(process.env.DAW_GRAPH12!=="1"){
    expect(rows).toEqual([]);
    return;
  }
  const region=page.getByRole("region",{name:"Gợi ý theo tình huống"});
  await region.getByRole("combobox").selectOption("Z01");
  const first=region.getByRole("link",{name:"Nghe vừa đủ và dừng chủ động"});
  await expect(first).toBeVisible();
  await first.focus();
  await page.screenshot({path:info.outputPath("map.png")});
  await first.press("Enter");
  await expect(page).toHaveURL(/self\/Z01\.01/);
});
