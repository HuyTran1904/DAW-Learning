import {test} from "./server";
import {expect} from "@playwright/test";

test("PC Vietnamese keys, tempo, revisions and two eight bar previews @pc", async({page,server},info)=>{
  await page.goto(server.url+"/studio/analyze");
  const ui=page.locator(".mixCoach"), input=ui.getByLabel("Câu hỏi cho Coach");
  const ask=async(text:string,expected:string)=>{
    await input.fill(text);
    const done=page.waitForResponse(r=>r.url().includes("/mix-coach?")&&r.request().method()==="POST");
    await input.press("Enter");
    const response=await done;
    expect(response.ok()).toBe(true);
    await expect(ui.locator("article")).toContainText(expected);
    return response.json();
  };
  for(const [text,result] of [
    ["Viết vòng hợp âm R&B 4 ô nhịp giọng Dm ở 85 BPM","Dm · 85 BPM · 4 ô"],
    ["Viết vòng hợp âm Neo Soul ở giọng Dm 8 bars","Dm · 120 BPM · 8 ô"],
    ["Viết vòng hợp âm R&B 4 ô nhịp ở giọng Fa thăng thứ","F#m · 120 BPM · 4 ô"],
    ["Gợi ý vòng hợp âm R&B 4 ô nhịp giọng Rê thứ, 90bpm","Dm · 90 BPM · 4 ô"],
    ["Viết vòng hợp âm Pop 8 ô ở Đô trưởng","C trưởng · 120 BPM · 8 ô"],
  ])await ask(text,result);
  const start=async()=>ask("Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM","Dm · 88 BPM · 4 ô");
  await start();await ask("Chuyển sang giọng Mi thứ giúp mình","Em · 88 BPM · 4 ô");
  await start();await ask("đổi tempo xuống 80 BPM","Dm · 80 BPM · 4 ô");
  await start();await ask("Vì sao lại chọn những hợp âm này?","điểm tựa");
  await start();await ask("Cho mình tăng lên 8 ô nhé","Dm · 88 BPM · 8 ô");
  const a=await ask("Cho em nghe thử với","A · Ngân dài");
  expect(a.demo_seconds).toBeCloseTo(8*240/88,3);
  expect(a.clips).toHaveLength(2);
  await ui.getByRole("button",{name:"B · Ngắt sớm"}).click();
  await page.screenshot({path:info.outputPath("listen.png")});
});

for(const [style,id] of [["Trap","trap"],["Modern Pop","pop"],["Pop Ballad","ballad"],["Neo-Soul","neo"],["Pop R&B","rnb"]]){
 test("PC start "+style+" by consent @pc", async({page,server})=>{
  await page.goto(server.url+"/studio/analyze");
  const input=page.getByLabel("Câu hỏi cho Coach");
  await input.fill("Em muốn làm bài "+style+" từ đầu đến cuối");
  await input.press("Enter");
  await page.locator(".mixCoach article").getByRole("link",{name:/Làm bài nhạc đầu tiên/}).click();
  await page.getByLabel("Dùng "+style+" cho bài mới").check();
  await page.getByLabel("Hồ sơ làm nhạc").fill("Learn");
  await page.getByLabel("Tên bài",{exact:true}).fill("Verse");
  await page.getByText("Tạo hoặc mở bài").click();
  await expect(page.getByRole("combobox",{name:"Dòng nhạc",exact:true})).toHaveValue(id);
 });
}
