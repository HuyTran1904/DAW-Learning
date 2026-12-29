import {test} from "./server";
import {expect} from "@playwright/test";
import {calibration} from "./signal151";

test.use({simulateTeacher:true});

test("PC quick focus on follow-up confirmation survives the next frame @pc",async({page,server})=>{
  await page.goto(server.url+"/studio/analyze");
  await page.getByRole("button",{name:"Gemini · gia sư",exact:true}).press("Enter");
  const desk=page.locator(".inspection14");
  await desk.locator(":scope > summary").press("Enter");
  await desk.getByLabel("Nguồn A").setInputFiles(calibration(2));
  await desk.getByText("Đo A",{exact:true}).press("Enter");
  await desk.getByLabel("Bản sửa B").setInputFiles(calibration(1));
  await desk.getByLabel(/Cùng dự án/).check();
  await desk.getByText("So A với B").press("Enter");
  const box=desk.locator(".tutor15").last();
  await box.getByRole("button",{name:/Duyệt dùng hằng ngày/}).press("Enter");
  await expect(box.locator(".lesson15")).toContainText("Mô phỏng");
  // Reproduce an immediate keyboard focus change as soon as the new controls
  // mount, before any delayed focus callback can steal the next Enter.
  await box.evaluate(el=>{
    const observer=new MutationObserver(()=>{
      const confirm=el.querySelector<HTMLButtonElement>("button.cta");
      if(!confirm || !el.querySelector(".hint15"))return;
      observer.disconnect();
      el.dataset.firstFocus=String(document.activeElement===el.querySelector("strong"));
      confirm.focus();
      requestAnimationFrame(()=>requestAnimationFrame(()=>{
        el.dataset.keptFocus=String(document.activeElement===confirm);
      }));
    });
    observer.observe(el,{childList:true,subtree:true});
  });
  await box.getByRole("button",{name:/giải thích dễ hơn/}).press("Enter");
  await expect(box).toHaveAttribute("data-kept-focus","true");
  await expect(box).toHaveAttribute("data-first-focus","true");
  await expect(box.getByRole("button",{name:/Xác nhận gửi Gemini/})).toBeFocused();
  const received=page.waitForResponse(r=>r.url().endsWith("/teacher15/send"));
  await page.keyboard.press("Enter");
  const response=await (await received).json();
  expect(response.audit).toMatchObject({provider:"mock",calls:1,follow:"easier"});
  await expect(box.locator(".lesson15")).toHaveAttribute("data-request",response.audit.id);
});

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

for(const method of ["typed","button first","typed first"]){
  test("PC three connected drum turns "+method+" @pc",async({page,server},info)=>{
    await page.goto(server.url+"/studio/analyze");
    await page.getByRole("button",{name:"Gemini · gia sư",exact:true}).press("Enter");
    await page.getByRole("button",{name:"Hỏi kiến thức",exact:true}).press("Enter");
    const input=page.getByLabel("Câu hỏi cho Coach");
    const box=page.locator(".tutor15").last();
    const sent:string[]=[];
    page.on("request",r=>{if(r.url().endsWith("/teacher15/send"))sent.push(r.postDataJSON().id)});
    let revision="";
    for(const [i,line] of ["Cho kick mạnh hơn và hi-hat nhẹ hơn, giữ snare, giữ nguyên nhịp.",
      "Cái sau em vẫn chưa nghe ra","Em đã solo rồi, nghe chung vẫn bị chìm"].entries()){
      if(i===1&&method==="button first"||i===2&&method==="typed first"){
        await box.getByRole("button",{name:i===1?/Cái sau/:/đã solo/}).press("Enter");
        await expect(box.locator(".lesson15")).toHaveCount(0);
      }else{
        await input.fill(line);
        const response=page.waitForResponse(r=>r.url().includes("/mix-coach?"));
        await input.press("Enter");
        const data=await (await response).json();
        expect(data.teacher15).toBeTruthy();
        if(i===2)expect(data.next_action.toLowerCase()).not.toContain("solo");
      }
      const preview=box.locator("pre");
      if(!await preview.isVisible())await box.locator("summary").press("Enter");
      const p=JSON.parse(await preview.innerText());
      if(!i)revision=p.revision;
      expect(p.revision).toBe(revision);
      expect(p.taught).toHaveLength(i);
      expect(p.constraints).toEqual(expect.arrayContaining(["keep force snare","keep tempo loop"]));
      if(i)expect(p.focus).toBe("hi-hat");
      if(i===2){
        expect(p.tried).toEqual(["solo hi-hat"]);
        expect(p.reported).toEqual(["unclear","masked in mix"]);
        await expect(box.locator(".hint15")).toContainText("giữ cả nhịp");
        await box.screenshot({path:info.outputPath("last.png")});
      }
      expect(sent).toHaveLength(i);
      await box.getByRole("button",{name:i?/Xác nhận gửi Gemini/:/Duyệt dùng hằng ngày/}).press("Enter");
      await expect(box.locator(".lesson15")).toContainText("Mô phỏng");
      await expect(box.locator(".lesson15")).toHaveAttribute("data-request",sent[i]);
    }
    expect(new Set(sent).size).toBe(3);
  });
}


for(const [name,question] of [
  ["selection","Lỡ Ctrl+A chọn sạch nốt trong Piano roll, bỏ chọn để chỉ sửa đuôi một nốt ra sao?"],
  ["sidechain","Muốn bass nhường kick mà máy không có Fruity Limiter, nén thế nào?"],
]){
  test("PC checked guidance and lesson "+name+" @pc",async({page,server},info)=>{
    await page.setViewportSize({width:1366,height:768});
    await page.goto(server.url+"/studio/analyze");
    await page.getByRole("button",{name:"Gemini · gia sư",exact:true}).press("Enter");
    await page.getByRole("button",{name:"Hỏi kiến thức",exact:true}).press("Enter");
    const input=page.getByLabel("Câu hỏi cho Coach");
    await input.fill(question);
    await input.press("Enter");
    const reply=page.locator("article.auroraCoachReply"),box=page.locator(".tutor15").last();
    const selection=name==="selection";
    await expect(reply).toContainText(selection?"giữ Ctrl và nhấp vào vùng trống":"chưa biết hai tiếng");
    await box.getByRole("button",{name:/Duyệt dùng hằng ngày/}).press("Enter");
    await expect(box.locator(".lesson15")).toContainText("Mô phỏng");
    await expect(box).toContainText(selection?"giữ Ctrl và nhấp vào vùng trống":"Thử nghe riêng tiếng trầm");
    if(selection)await expect(box.locator(".lesson15")).not.toContainText(/nhấp|bấm|click/i);
    else {
      await expect(box).toContainText("Chưa có bản thu");
      for(const label of ["Dữ kiện đã có","Giả thuyết","Tự kiểm","Giới hạn"])
        await expect(box.locator(".lesson15")).toContainText(label);
    }
    await expect(box).toContainText("Mô phỏng, không tính phí");
    await box.screenshot({path:info.outputPath(name+".png")});
    if(selection){
      await box.getByRole("button",{name:"Giải thích cách bỏ chọn dễ hơn"}).press("Enter");
      await expect(box.locator(".hint15")).toContainText("giữ Ctrl và nhấp vào vùng trống");
      await expect(box.locator(".hint15")).toContainText("Đếm lại");
      await expect(box).not.toContainText("Em vẫn chưa nghe ra");
    }
  });
}
