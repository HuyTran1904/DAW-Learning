const {chromium,expect}=require("@playwright/test");
const {pathToFileURL}=require("node:url");
const path=require("node:path");
(async()=>{
 const browser=await chromium.launch({channel:"msedge",headless:true,args:["--disable-gpu"]});
 try{
 const page=await browser.newPage({viewport:{width:1280,height:720}});
 const errors=[];
 page.on("pageerror",e=>errors.push(e.message));
 page.on("request",r=>{if(!r.url().startsWith("file:")&&!r.url().startsWith("data:"))errors.push("external")});
 await page.goto(pathToFileURL(process.argv[2]).href);
 const all=page.locator("article"),shown=page.locator("article:visible");
 await expect(all).toHaveCount(500);
 await expect(page.locator("audio")).toHaveCount(8);
 for(const [key,n] of [["intent",24],["review",52],["teaching",424]]){
  await page.getByLabel("Nhiệm vụ").selectOption(key);
  await expect(shown).toHaveCount(n);
 }
 await page.getByLabel("Nhiệm vụ").selectOption("review");
 await page.locator('article[data-item="local-60-review-01"] summary').click();
 const sounds=page.locator("audio");
 for(let i=0;i<8;i++){
  const sound=sounds.nth(i);
  await expect.poll(()=>sound.evaluate(a=>a.duration)).toBeCloseTo(1,3);
  await sound.evaluate(a=>{a.muted=true;return a.play()});
 }
 expect(await sounds.evaluateAll(list=>list.filter(a=>!a.paused).length)).toBeLessThanOrEqual(1);
 await page.locator('article[data-item="local-60-review-01"]').screenshot({path:path.join(process.env.DAW_RUN,"draft.png")});
 expect(await page.locator("article select").evaluateAll(items=>items.every(x=>!x.value))).toBe(true);
 for(const width of [1280,1366,1440,1536,1920]){
  await page.setViewportSize({width,height:720});
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
 }
 expect(errors).toEqual([]);
 console.log("500 pending, 8 WAV, filters and desktop widths passed");
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
