// Offline, one desktop context at a time. No fixture responses are injected.
const { chromium }=require("../frontend/node_modules/playwright");
const { spawn,execFileSync }=require("node:child_process");
const { once }=require("node:events");
const { createInterface }=require("node:readline");
const { join,resolve }=require("node:path");
const fs=require("node:fs");

const out=process.env.DAW_RUN;
if(!out||process.env.GEMINI_API_KEY||process.env.DAW_DISABLE_LOCAL_MODEL!=="1")throw Error("Offline only");
const python=resolve(".venv/Scripts/python.exe");
const questions=JSON.parse(execFileSync(python,["-c",`from tools.lock14 import frozen
from tools.eval13 import INIT
import json
print(json.dumps([INIT,frozen()]))`],{encoding:"utf8"}));
const normalized=text=>text.replace(/\s+/g," ").trim();

async function run(browser,root,mode){
  const dir=join(out,"daw-react-"+mode);
  fs.mkdirSync(dir);
  const child=spawn(python,["-u","-m","api.e2e",dir,"0"],{cwd:root,
    env:{...process.env,DAW_KB:join(dir,"kb"),DAW_GRAPH12:mode[0],DAW_AGENT12:mode[1]},
    stdio:["pipe","pipe","inherit"]});
  const stopped=once(child,"exit");
  const lines=createInterface({input:child.stdout});
  const page=await browser.newPage({viewport:{width:1366,height:768}});
  const errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("console",m=>{if(m.type()==="error")errors.push(m.text().slice(0,160))});
  try{
    const [port]=await Promise.race([once(lines,"line"),stopped.then(()=>{throw Error("startup")})]);
    await page.goto("http://127.0.0.1:"+port+"/studio/analyze");
    const ui=page.locator(".mixCoach");
    const input=ui.getByLabel("Câu hỏi cho Coach");
    const article=ui.locator("article.auroraCoachReply");
    const reset=ui.getByRole("button",{name:"Cuộc trò chuyện mới",exact:true});
    async function ask(prompt){
      await input.fill(prompt);
      const done=page.waitForResponse(r=>r.url().includes("/mix-coach?"));
      await input.press("Enter");
      const response=await done;
      if(!response.ok())throw Error("HTTP "+response.status());
      const a=await response.json();
      if(a.cloud?.calls||a.inference?.calls)throw Error("unexpected provider");
      await article.filter({hasText:a.summary}).waitFor({state:"visible"});
      await input.waitFor({state:"visible"});
      const result=await article.evaluate(el=>({
        visible:el.innerText,actions:Array.from(el.querySelectorAll(".firstAction"),x=>x.innerText),
        overflow:el.scrollWidth-el.clientWidth
      }));
      const direct=normalized(result.visible).includes(normalized(a.next_action));
      const steps=a.claims.filter(c=>c.kind==="procedure");
      const linked=steps.length>1&&steps.every(c=>normalized(result.visible).includes(normalized(c.text)));
      return {a,visible:direct||linked,overflow:result.overflow};
    }
    const rows=[];
    for(const [id,row] of questions[1].entries()){
      if(row[0]==="measure")continue;
      await reset.press("Enter");
      await article.waitFor({state:"detached"});
      const dialogue=row[0]==="dialogue";
      const prev=dialogue?await ask(questions[0]):null;
      const answer=await ask(row.at(-1));
      const checks=[answer];
      if(dialogue&&row[1]==="undo")checks.push(await ask("Hoàn tác"));
      if(dialogue&&row[1]==="topic")checks.push(await ask("Mở Piano roll thế nào?"));
      if(prev)checks.push(prev);
      const a=answer.a;
      rows.push({id,group:row[0],scope:a.scope,ids:a.sources.map(s=>s.id.split(":")[0]),
        action:a.next_action,visible:checks.every(r=>r.visible),overflow:Math.max(...checks.map(r=>r.overflow)),
        tempo:a.conversation?.composition?.tempo,after:checks[1]?.a?.conversation?.composition?.tempo});
      if(rows.length%50===0)console.log(mode,rows.length);
      if(rows.length===1||[33,205,260].includes(id)){
        await article.screenshot({path:join(dir,id+".png")});
      }
      fs.writeFileSync(join(out,mode+".json"),JSON.stringify({rows,errors}));
    }
    console.log(mode,"hidden",rows.filter(r=>!r.visible).length,"overflow",rows.filter(r=>r.overflow>2).length,"errors",errors.length);
    if(errors.length||rows.length!==250||rows.some(r=>!r.visible||r.overflow>2))process.exitCode=1;
  }finally{
    child.stdin.end();
    await page.close();
    await stopped;
    lines.close();
  }
}
(async()=>{
  const browser=await chromium.launch({channel:"msedge",headless:true,args:["--disable-gpu"]});
  try{
    for(const mode of ["00","10","01","11"])await run(browser,resolve(process.argv[2]??"."),mode);
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
