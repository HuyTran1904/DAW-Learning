import {test} from "./server";
import {expect} from "@playwright/test";
import {calibration} from "./signal151";

test.use({simulateTeacher:true});
for(const [width,height] of [[1366,768],[1536,864],[1920,1080]])for(const zoom of [1,1.25]){
  test("Three turns in one PC session "+width+" "+zoom+" @pc",async({page,server},info)=>{
    const audio=zoom===1.25;
    await page.setViewportSize({width,height});
    await page.goto(server.url+"/studio/analyze");
    await page.evaluate(z=>document.documentElement.style.zoom=String(z),zoom);
    await page.getByRole("button",{name:"Gemini · gia sư",exact:true}).press("Enter");
    const requests:string[]=[];
    page.on("request",r=>{if(r.url().endsWith("/teacher15/send"))requests.push(r.postDataJSON().id)});
    const desk=page.locator(".inspection14");
    if(audio){
      await desk.locator(":scope > summary").press("Enter");
      await desk.getByLabel("Nguồn A").setInputFiles(calibration(2));
      await desk.getByText("Đo A",{exact:true}).press("Enter");
      await desk.getByLabel("Bản sửa B").setInputFiles(calibration(1));
      await desk.getByLabel(/Cùng dự án/).check();
      await desk.getByText("So A với B").press("Enter");
      await expect(desk).toContainText("-6.0206");
    }else{
      const input=page.getByLabel("Câu hỏi cho Coach");
      await input.fill("Cho kick mạnh hơn và hi-hat nhẹ hơn, giữ nhịp");
      await input.press("Enter");
    }
    const box=page.locator(".tutor15").last();
    let revision="";
    for(let i=0;i<3;i++){
      if(i){
        const follow=audio?(i===1?/giải thích dễ hơn/:/đã đảo thứ tự/):(i===1?/Cái sau/:/đã solo/);
        await box.getByRole("button",{name:follow}).press("Enter");
        await expect(box.locator(".hint15")).toContainText(audio?(i===1?"câu nói":"Che nhãn"):"hi-hat");
      }
      const preview=box.locator("pre");
      if(!await preview.isVisible())await box.locator("summary").press("Enter");
      const p=JSON.parse(await preview.innerText());
      if(!i)revision=p.revision;
      expect(p.revision).toEqual(revision);
      expect(p.taught).toHaveLength(i);
      if(i===2)expect(p.tried).toEqual([audio?"reverse AB":"solo hi-hat"]);
      expect(requests).toHaveLength(i);
      const button=box.getByRole("button",{name:i?/Xác nhận gửi Gemini/:/Duyệt dùng hằng ngày/});
      await button.scrollIntoViewIfNeeded();
      await button.focus();
      await button.click({trial:true});
      await expect(button).toBeFocused();
      if(i===2)await page.screenshot({path:info.outputPath("third.png")});
      await button.press("Enter");
      await expect(box.locator(".lesson15")).toContainText("Mô phỏng");
      expect(requests).toHaveLength(i+1);
      expect(await box.locator(".lesson15").getAttribute("data-request")).toBe(requests[i]);
    }
    expect(new Set(requests).size).toBe(3);
    await expect(box).toContainText(audio?"Che tên":"Giữ nguyên nền");
    if(audio)await desk.getByLabel("Nguồn A").setInputFiles(calibration(3));
    else await page.getByLabel("Mục tiêu buổi học").fill("Đổi bài");
    await expect(page.locator(".lesson15")).toHaveCount(0);
    await page.reload();
    await expect(page.locator(".tutor15")).toHaveCount(0);
  });
}
