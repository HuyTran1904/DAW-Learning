const { chromium, expect } = require("@playwright/test");
const { join } = require("node:path");
const { readFileSync } = require("node:fs");

async function check() {
  const origin = new URL(process.argv[2]).origin;
  const browser = await chromium.launch({ channel: "msedge", headless: true, args: ["--disable-gpu"] });
  try {
    const page = await browser.newPage({viewport:{width:1366,height:768}});
    const errors = [];
    page.on("pageerror", err => errors.push(err.message));
    page.on("console", m => {if(m.type()==="error") errors.push(m.text())});
    await page.route("**/*", route => {
      if (new URL(route.request().url()).origin === origin) return route.continue();
      errors.push("external");
      return route.abort();
    });
    for (const [path, selector] of [["/today",".hero"],["/practice",".pads"],["/learn/song",".songDesk"],["/studio/analyze",".mixCoach"]]) {
      await page.goto(origin+path);
      await page.locator(selector).first().waitFor();
      const asset=await page.locator('script[type=module][src]').first().getAttribute("src");
      expect(readFileSync("dist/index.html","utf8")).toContain(asset);
      await page.screenshot({path:join(process.env.PC_STAGE,path.split("/")[1]+".png")});
    }
    const ui=page.locator(".mixCoach");
    const input=ui.getByLabel("Câu hỏi cho Coach");
    for(const [question,want] of [
      ["Viết vòng hợp âm R&B 4 ô nhịp giọng Rê thứ","Dm → B♭ → F → C"],
      ["Hợp âm D9 gồm những nốt gì?","D – F♯ – A – C – E"]]){
      await input.fill(question);
      await input.press("Enter");
      await expect(ui.locator("article")).toContainText(want);
    }
    await ui.getByRole("button",{name:"Nghe ví dụ A/B"}).click();
    await ui.getByRole("button",{name:"B · D9"}).click();
    await expect(ui.getByRole("button",{name:"Dừng nghe"})).toBeVisible();
    await page.screenshot({path:join(process.env.PC_STAGE,"audition.png")});
    await ui.getByRole("button",{name:"Dừng nghe"}).click();
    expect(errors).toEqual([]);
    console.log(browser.version(),"today practice studio FL D9 OK");
  } finally { await browser.close(); }
}
check().catch(e=>{console.error(e);process.exitCode=1});
