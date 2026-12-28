import {test} from "./server";
import {expect} from "@playwright/test";

function midi(offsets:number[]){
  const track:number[]=[];
  let tick=0;
  for(const [bar,d] of offsets.entries()){
    const next=bar*1920+d,delta=next-tick;
    if(delta>=128)track.push(128+(delta>>7));
    track.push(delta&127,144,42,80,64,128,42,0);
    tick=next+64;
  }
  track.push(0,255,47,0);
  return {name:"take.mid",mimeType:"audio/midi",buffer:Buffer.from([
    ...Buffer.from("MThd"),0,0,0,6,0,0,0,1,1,224,...Buffer.from("MTrk"),0,0,0,track.length,...track])};
}
test("PC MIDI one timestamp for card, notes and preview @pc",async({page,server},info)=>{
  await page.goto(server.url+"/studio/analyze");
  await page.getByRole("button",{name:"Gemini · gia sư",exact:true}).press("Enter");
  const desk=page.locator(".inspection14");
  await desk.locator(":scope > summary").press("Enter");
  await desk.getByLabel("Nguồn A").setInputFiles(midi([3,5,6]));
  await desk.getByText("Đo A",{exact:true}).press("Enter");
  await desk.getByLabel("Bản sửa B").setInputFiles(midi([7,10,32]));
  await desk.getByLabel(/Cùng dự án/).check();
  const reply=page.waitForResponse(r=>r.url().includes("inspect14?")&&r.url().includes("expected"));
  await desk.getByText("So A với B").press("Enter");
  const data=await (await reply).json();
  expect(data.card.at).toBeCloseTo((3840+6)/960,8);
  expect(data.card.measured).toContain("Ô 3, phách 1, nốt 42 · 6 → 32");
  await expect(desk).toContainText("Ô 3, phách 1 (4.0062");
  await desk.getByText("Xem dữ liệu gửi Google").press("Enter");
  const packet=JSON.parse(await desk.locator("pre").innerText());
  expect(packet.facts[0]).toBe(data.card.measured);
  await desk.locator(".tutor15").first().screenshot({path:info.outputPath("midi.png")});
});
