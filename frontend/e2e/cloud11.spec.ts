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
