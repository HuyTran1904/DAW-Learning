import {test} from "./server";
import {expect} from "@playwright/test";
test("PC cloud consent and missing key remain local @pc",async({page,server})=>{
  await page.goto(server.url+"/profile");
  const settings=page.locator(".cloudSettings");
  await expect(settings.getByText("Ngoại tuyến",{exact:true})).toHaveAttribute("aria-pressed","true");
  await settings.getByText("Đồng ý dùng Gemini").click();
  await settings.getByText("Kiểm tra Gemini",{exact:true}).click();
  await expect(settings.locator("summary")).toContainText("chưa có khóa");
  await settings.getByText("Ngoại tuyến",{exact:true}).click();
  await expect(settings.getByText("Kiểm tra Gemini",{exact:true})).toHaveCount(0);
});

test("PC explanation changes independently of the offline result @pc",async({page,server})=>{
  await page.goto(server.url+"/studio/analyze");
  const input=page.getByLabel("Câu hỏi cho Coach");
  const ui=page.locator(".mixCoach article");
  let direct="";
  await page.route("**/mix-coach?*",async route=>{
    const response=await route.fetch();
    const json=await response.json();
    expect(json.observations).toEqual([]);
    expect(json.summary).toContain("cân bằng âm sắc");
    await route.fulfill({response,json:{...json,lesson11:{direct,claims:[],action:"Nghe lại tiếng đàn",check:"So âm sắc",hypothesis:"",limit:"",followup:""}}});
  });
  for(direct of ["Thử tiếng đàn trước.","So giọng với tiếng đàn."]){
    await input.fill("EQ là gì?");await input.press("Enter");
    await expect(ui.getByRole("heading",{name:direct})).toBeVisible();
  }
});
