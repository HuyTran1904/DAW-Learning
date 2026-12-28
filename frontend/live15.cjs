// Exercise the shipped PC controls, never inject replies or call a provider from JS.
const { chromium }=require("playwright");
const { join }=require("node:path");
const { createHash }=require("node:crypto");
const [url,work,code,prompt]=process.argv.slice(2);
const hash=x=>createHash("sha256").update(x).digest("hex");
(async()=>{
 const browser=await chromium.launch({channel:"msedge",headless:true,args:["--disable-gpu"]});
 try{
  const page=await browser.newPage({viewport:{width:1366,height:768}});
  page.setDefaultTimeout(11000);
  const errors=[];
  page.on("pageerror",()=>errors.push("page"));
  page.on("console",m=>{if(m.type()==="error")errors.push("console")});
  await page.goto(url+"/studio/analyze");
  const ui=page.locator(".mixCoach");
  const button=(root,name)=>root.getByRole("button",{name,exact:true});
  await button(ui,"Gemini · gia sư").click();
  let box=ui;
  if(["G4","G5","G6"].includes(code)){
   box=ui.locator(".inspection14");
   await box.locator("summary").first().click();
   const midi=code==="G4",ext=midi?".mid":".wav";
   await box.getByLabel("Phong cách thử").selectOption(midi?"Trap":"R&B");
   await box.getByLabel("Nguồn A").setInputFiles(join(work,"A"+ext));
   await button(box,"Đo A").click();
   await box.getByLabel("Bản sửa B").setInputFiles(join(work,"B"+ext));
   await box.getByLabel(/Cùng dự án/).check();
   await button(box,"So A với B").click();
   await box.getByText(midi?/xa lưới hơn/:/B trừ A/).first().waitFor();
  }else{
   await button(ui,"Hỏi kiến thức").click();
   const field=ui.getByLabel("Câu hỏi cho Coach");
   await field.fill(prompt);
   await field.press("Enter");
   await ui.locator("article.auroraCoachReply").waitFor();
  }
  const tutor=box.locator(".tutor15").last();
  const submit=button(tutor,"Xác nhận gửi Gemini");
  await submit.waitFor();
  if(code==="G6"){
   await button(tutor,"Em vẫn chưa nghe ra, giải thích dễ hơn").click();
   await tutor.getByText(/Giải thích dễ hơn · cùng dữ kiện/).waitFor();
  }
  await tutor.locator("summary").click();
  const r=page.waitForResponse(r=>r.url().endsWith("/teacher15/send"),{timeout:45000});
  await submit.click();
  const answer=await (await r).json(),audit=answer.audit;
  const lesson=tutor.locator(".lesson15");
  const result={id:audit.id,displayed:false,reason:audit.reason};
  if(answer.lesson){
   await lesson.waitFor();
   const text=await lesson.innerText();
   result.displayed=await lesson.getAttribute("data-request")===audit.id &&
      Object.values(answer.lesson).every(s=>text.includes(s)) &&
      text.includes(audit.provider==="mock"?"Mô phỏng":"Gemini đã trả lời") && errors.length===0;
   const balance=(await tutor.innerText()).match(/còn (\d+) lượt/);
   result.remaining=balance?Number(balance[1]):null;
   result.digest=hash(JSON.stringify(answer.lesson));
   result.explanation=hash(answer.lesson.explanation);
  }
  if(!answer.lesson)await tutor.getByText(/Đã chuyển về ngoại tuyến/).waitFor();
  await tutor.screenshot({path:join(work,code+".png")});
  console.log(JSON.stringify(result));
 }finally{await browser.close()}
})().catch(e=>{console.error(e.name);process.exitCode=1});
