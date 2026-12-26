import {chromium,expect} from "@playwright/test";
import {mkdir,writeFile} from "node:fs/promises";
import {join} from "node:path";
import {test} from "./server";

for(const [width,height,zoom] of [[1366,768,100],[1920,1080,100],[1920,1080,125]]){
  test("PC controls on desktop "+width+" at "+zoom+"% @pc",async({server},info)=>{
    const profile=info.outputPath("desktop");
    await mkdir(join(profile,"Default"),{recursive:true});
    await writeFile(join(profile,"Default","Preferences"),JSON.stringify({
      partition:{default_zoom_level:{x:Math.log(zoom/100)/Math.log(1.2)}}}));
    const context=await chromium.launchPersistentContext(profile,{channel:"msedge",headless:true,
      viewport:zoom===100?{width,height}:null,args:["--disable-gpu","--window-size="+width+","+height]});
    try{
      const page=context.pages()[0];
      await page.route("**/*",r=>new URL(r.request().url()).origin===server.url?r.continue():r.abort());
      const errors:string[]=[];
      page.on("pageerror",e=>errors.push(e.message));
      for(const [path,selector,tag] of [["/today",".hero","home"],["/studio/analyze",".mixCoach","coach"],["/learn/song?style=trap",".songDesk","study"]]){
        await page.goto(server.url+path);
        await page.locator(selector).first().waitFor();
        if(tag==="study"){
          await page.getByLabel("Hồ sơ làm nhạc").fill("PC");
          await page.getByLabel("Tên bài").fill("Demo");
          await page.getByLabel("Dùng Trap cho bài mới").check();
          await page.getByRole("button",{name:"Tạo hoặc mở bài"}).click();
          const ui=page.locator(".studies");
          await ui.locator("summary").click();
          await ui.getByLabel(/Tôi chọn mục tiêu/).check();
          await ui.getByLabel("Bản MIDI A").click({trial:true});
          await ui.getByRole("button",{name:"Đề bài",exact:true}).click({trial:true});
          await ui.locator(".coachPlayer").scrollIntoViewIfNeeded();
        }
        await page.evaluate(()=>document.fonts.ready);
        const size=await page.evaluate(()=>[innerWidth,innerHeight,document.documentElement.scrollWidth]);
        expect(size[2]).toBeLessThanOrEqual(size[0]+1);
        if(zoom===125)expect(size[0]).toBeLessThan(width*.9);
        else expect(size.slice(0,2)).toEqual([width,height]);
        console.log(tag,size);
        await page.screenshot({path:info.outputPath(tag+"-"+width+"-"+zoom+".png")});
      }
      expect(errors).toEqual([]);
    }finally{await context.close()}
  });
}
