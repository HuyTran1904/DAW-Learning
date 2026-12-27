// No routes, screenshots, traces, retries, browser storage or API credentials.
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const path=require("node:path");
const [url,id,folder,mode,question]=process.argv.slice(2);
async function main(){
 const browser=await chromium.launch({channel:"msedge",headless:true,args:["--disable-gpu","--enable-automation"]});
 try {
  const page=await browser.newPage({viewport:{width:1366,height:768}});
  page.setDefaultTimeout(42000);
  let r,container;
  const pc14=id.startsWith("H");
  const modern=pc14||id.startsWith("G");
 const receiptLabel=mode==="live"?(modern?"Gemini chọn trọng tâm, giả thuyết và cách tự kiểm":"Gemini chọn cách luyện và câu tự kiểm"):"Mô phỏng";
 if(id==="L2"||id==="G2"||id==="H4"){
   await page.goto(url+"/learn/song?style=trap");
   await page.getByLabel("Hồ sơ làm nhạc").fill("PC");
   await page.getByLabel("Tên bài").fill("Listen");
   await page.getByLabel("Dùng Trap cho bài mới").check();
   await page.getByRole("button",{name:"Tạo hoặc mở bài"}).click();
   const ui=page.locator(".studies");
   await ui.locator("summary").first().click();
   await ui.getByText(/Gửi số đo vị trí/).waitFor();
   await ui.getByLabel(/Tôi chọn mục tiêu/).check();
   for(const slot of ["A","B"]){
    const wait=page.waitForResponse(x=>x.request().method()==="POST"&&x.url().includes("/studies/hats?"));
    await ui.getByLabel("Bản MIDI "+slot).setInputFiles(path.join(folder,slot+".mid"));
    const response=await wait;
    assert(response.request().headers()["x-coach-action"]);
    if(response.status()!==200)console.error("HTTP-"+slot+"-"+response.status());
    assert.equal(response.status(),200);
    if(modern&&slot==="B")r=await response.json();
    await ui.locator(".measured").waitFor();
    if(slot==="A")await ui.getByLabel("Bản MIDI B").waitFor();
   }
   container=ui.locator(".measured");
   const box=container.locator(".atelierEvidenceBox").first();
   await box.waitFor();
   if(pc14){
    assert.equal(r.lesson11.frame13.version,"pc-14.0");
    await box.locator("summary").filter({hasText:"Giải thích sâu hơn"}).click();
   }
   const text=await box.innerText();
   const check=(await box.locator("p").nth(1).innerText()).replace(/^Tự kiểm · /,"");
   assert(text.includes("b2-grid") && text.includes("xa đích hơn"));
   assert((await container.innerText()).includes(receiptLabel));
   if(modern)assert(text.includes("gần đích hơn") && text.includes("b1-grid"));
   const receipt=container.locator(".inference code");
   const [id,revision]=(await receipt.textContent()).split(" ");
   if(modern){
    await box.scrollIntoViewIfNeeded();
    await page.screenshot({path:path.join(folder,"study.png")});
   }
   console.log(JSON.stringify({dom:true,id,revision,...(modern?{used:r.lesson11.claims.flatMap(c=>c.evidence_ids),source_ids:(r.sources12||[]).map(x=>x.id.split(":")[0])}:{}),check:require("node:crypto").createHash("sha256").update(check).digest("hex")}));
   return;
  }else{
   await page.goto(url+"/studio/analyze");
   container=page.locator(".mixCoach article");
   await page.locator(".mixCoach").getByText(/gemini-helium/).first().waitFor();
   const input=page.getByLabel("Câu hỏi cho Coach");
   async function setup(text){
    await input.fill(text);
    const pending=page.waitForResponse(x=>x.url().includes("/mix-coach?"));
    await input.press("Enter");
    const response=await pending;
    const data=await response.json();
    assert.equal(data.cloud?.calls||0,0);
    await container.getByText(data.summary,{exact:true}).first().waitFor();
    return data;
   }
   let base;
   if(id==="H1") base=await setup("Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM");
   if(id==="H6") base=await setup("Chưa có file, đo RMS bài em");
   if(id==="H5"){
    await page.getByLabel("Chọn âm thanh").setInputFiles(path.join(folder,"A.wav"));
    await page.getByText("Đo lại bản B",{exact:true}).click();
    await page.getByLabel("Chọn bản B").setInputFiles(path.join(folder,"B.wav"));
    await page.getByLabel("Tôi đã căn cùng mốc").check();
   }
   await input.fill(question);
   const wait=page.waitForResponse(x=>x.url().includes("/mix-coach?")&&x.request().method()==="POST");
   if(id==="H5")await page.getByText("Đối chiếu tại mốc A",{exact:true}).click();
   else await input.press("Enter");
   const response=await wait;
   const q=JSON.parse(decodeURIComponent(response.request().headers()["x-question"]));
   assert(q.guided && q.cloud);
   r=await response.json();
   assert.equal(response.status(),200);
   if(pc14 && ["H1","H3","H6"].includes(id)){
    assert.equal(r.cloud?.calls||0,0);
    if(id==="H1")assert.deepEqual(r.conversation,base.conversation);
    else assert.equal(r.scope,"missing");
    if(id==="H3")assert(r.next_action.includes("plugin")&&!/fruity limiter/i.test(JSON.stringify(r)));
    await container.getByText(r.summary,{exact:true}).first().waitFor();
    console.log(JSON.stringify({dom:true,calls:0}));
    return;
   }
   if(modern){
    assert.equal(r.lesson11?.frame13?.version,pc14?"pc-14.0":"pc-13.1");
    if(id==="H2")assert(r.lesson11.action.includes("sang phải")&&r.lesson11.action.includes("thấp hơn"));
    if(id==="H5")assert(r.observations.length===2&&r.observations.every(o=>o.unit==="Hz"&&Math.abs(o.value-440)<1));
    assert(r.cloud.applied.includes(pc14?"self_check":"check") && r.cloud.applied.includes("intent"));
    if(id==="G1")assert(r.sources[0].id.startsWith("fl-edit:") && r.lesson11.action.includes("mép phải"));
    if(id==="G3"){
     assert.equal(r.trace12[0].result,"conflict");
     assert(r.trace12.some(t=>t.tool==="graph" && t.ids.length===2));
     assert.equal(r.lesson11.claims.length,2);
     assert(/Velocity/.test(r.lesson11.action)&&/EQ/.test(r.lesson11.action));
     assert(!/swing/i.test(JSON.stringify(r.lesson11)));
    }
   }
   if(id==="L1"){
    assert(r.sources.some(s=>s.id.startsWith("trap-potila:")));
    assert(/chưa đo/i.test(r.lesson11.limit));
   }
   if(id==="L3"){
    assert(r.trace12?.some(s=>s.tool==="graph"&&s.ids.length>0));
    assert(r.trace12.some(s=>s.next==="expand"));
    assert(r.lesson11.claims.length>=2);
    assert(/kick/i.test(r.lesson11.direct)&&/nhún/i.test(r.lesson11.direct));
   }
  }
  assert.equal(r.cloud.status,mode==="live"?"applied":"simulated");
  assert.equal(r.cloud.provider,mode==="live"?"gemini":"mock");
  assert(r.cloud.applied.length && r.cloud.calls===1 && r.cloud.http_status===200);
  const box=container.locator(".atelierEvidenceBox").first();
  await box.waitFor();
  if(pc14){
    for(const name of ["Tại sao?","Giải thích sâu hơn","Em vẫn chưa nghe ra"])
      await box.locator("summary").getByText(name,{exact:true}).or(box.locator("summary").filter({hasText:name})).first().click();
  }
  const text=await box.innerText();
  for(const key of ["direct","action","check","limit"])assert(text.includes(r.lesson11[key]));
  assert(!text.includes("toàn bài hay hơn"));
  if(modern){
   for(const key of ["hypothesis","followup"])assert(text.includes(r.lesson11[key]));
   await page.screenshot({path:path.join(folder,"coach.png")});
  }
  const label=await container.innerText();
  assert(label.includes(receiptLabel));
  console.log(JSON.stringify({dom:true,id:r.cloud.request_id,source_ids:(r.sources||[]).map(x=>x.id.split(":")[0]),
    used:r.lesson11.claims.flatMap(c=>c.evidence_ids),trace:r.trace12||[]}));
 }finally{await browser.close()}
}
main().catch(error=>{console.error("DOM validation failed at "+(error.stack?.split("\n").find(l=>l.includes("live12.cjs:"))?.match(/live12.cjs:\d+/)?.[0]||"browser"));process.exitCode=1});
