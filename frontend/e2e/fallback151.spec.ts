import {test} from "./server";
import {expect} from "@playwright/test";
import {calibration} from "./signal151";

for(const fault of ["scope","usage","repeat"] as const){
  test.describe("PC simulator "+fault,()=>{
    test.use({simulateTeacher:fault});
    test("rejected WAV lesson stays local @pc",async({page,server},info)=>{
      await page.setViewportSize({width:1366,height:768});
      await page.goto(server.url+"/studio/analyze");
      await page.getByRole("button",{name:"Gemini · gia sư",exact:true}).press("Enter");
      const desk=page.locator(".inspection14");
      await desk.locator(":scope > summary").press("Enter");
      await desk.getByLabel("Nguồn A").setInputFiles(calibration(2));
      await desk.getByText("Đo A",{exact:true}).press("Enter");
      await desk.getByLabel("Bản sửa B").setInputFiles(calibration(1));
      await desk.getByLabel(/Cùng dự án/).check();
      await desk.getByText("So A với B").press("Enter");
      const card=desk.locator(".tutor15").first(),box=desk.locator(".tutor15").last();
      await expect(card).toContainText("-6.0206");
      const measured=await card.innerText();
      const sent:string[]=[];
      page.on("request",r=>{if(r.url().endsWith("/teacher15/send"))sent.push(r.postDataJSON().id)});
      if(fault==="repeat"){
        await box.getByRole("button",{name:/Duyệt dùng hằng ngày/}).press("Enter");
        await expect(box.locator(".lesson15")).toContainText("Mô phỏng");
        await box.getByRole("button",{name:/giải thích dễ hơn/}).press("Enter");
        await expect(box.locator(".hint15")).toContainText("câu nói");
      }
      const received=page.waitForResponse(r=>r.url().endsWith("/teacher15/send"));
      await box.getByRole("button",{name:fault==="repeat"?/Xác nhận gửi Gemini/:/Duyệt dùng hằng ngày/}).press("Enter");
      const result=await (await received).json();
      expect(result.audit.provider).toBe("mock");
      expect(result.lesson).toBeNull();
      expect(result.audit.applied).toEqual([]);
      await expect(box.getByRole("status")).toContainText("Đã chuyển về ngoại tuyến");
      await expect(box.locator(".lesson15")).toHaveCount(0);
      await expect(box.getByRole("button")).toHaveCount(0);
      if(fault==="scope"){
        expect(result.audit).toMatchObject({gate:"scope",field_name:"exercise",category:"level_vocabulary",
          vocabulary_class:"audio_subject"});
        expect(JSON.stringify(result)).not.toContain("tiếng đàn mới");
        await expect(desk).not.toContainText("tiếng đàn mới");
        await expect(box.getByRole("status")).toContainText("bật cân RMS, nghe cùng mốc rồi đảo thứ tự");
      }else if(fault==="usage"){
        expect(result.audit).toMatchObject({reason:"usage",held:true});
        await expect(box.getByRole("status")).toContainText("số token");
      }else{
        expect(result.audit.gate).toBe("repeated");
        await expect(box.getByRole("status")).toContainText("trùng");
        await expect(box.locator(".hint15")).toContainText("câu nói");
      }
      expect(await card.innerText()).toBe(measured);
      await expect(card).toContainText("đảo thứ tự");
      await box.screenshot({path:info.outputPath(fault+".png")});
      expect(sent).toHaveLength(fault==="repeat"?2:1);
      expect(new Set(sent).size).toBe(sent.length);
    });
  });
}
