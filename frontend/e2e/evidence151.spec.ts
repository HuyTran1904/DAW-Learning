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
  const positions=desk.getByRole("list",{name:"Thay đổi vị trí theo ô nhịp"});
  await desk.getByText("So từng đầu nốt đã đổi",{exact:false}).press("Enter");
  await expect(positions.getByRole("listitem")).toHaveCount(3);
  await expect(positions).toContainText("xa lưới hơn 26 tick");
  await expect(desk).toContainText("chưa cho biết âm sắc");
  await desk.locator(".timing151").screenshot({path:info.outputPath("bars.png")});
  await desk.getByText("Xem dữ liệu gửi Google").press("Enter");
  const packet=JSON.parse(await desk.locator("pre").innerText());
  expect(packet.facts[0]).toBe(data.card.measured);
  await desk.locator(".tutor15").first().screenshot({path:info.outputPath("midi.png")});
});


test("PC hai ô MIDI thay đổi trái chiều @pc",async({page,server},info)=>{
  await page.goto(server.url+"/studio/analyze");
  await page.getByRole("button",{name:"Gemini · gia sư",exact:true}).press("Enter");
  const desk=page.locator(".inspection14");
  await desk.locator(":scope > summary").press("Enter");
  await desk.getByLabel("Phong cách thử").selectOption("Trap");
  await desk.getByLabel("Nguồn A").setInputFiles(midi([24,6]));
  await desk.getByText("Đo A",{exact:true}).press("Enter");
  await desk.getByLabel("Bản sửa B").setInputFiles(midi([8,18]));
  await desk.getByLabel(/Cùng dự án/).check();
  await desk.getByText("So A với B").press("Enter");
  const card=desk.locator(".tutor15").first();
  await card.locator(".timing151 summary").press("Enter");
  const changes=card.getByRole("listitem");
  await expect(changes.nth(0)).toContainText("24 → 8 tick, gần lưới hơn 16 tick");
  await expect(changes.nth(1)).toContainText("6 → 18 tick, xa lưới hơn 12 tick");
  await expect(changes.nth(0)).toContainText("B sớm hơn A 16 tick");
  await expect(changes.nth(1)).toContainText("B muộn hơn A 12 tick");
  await expect(changes.nth(0)).toContainText("B bám lưới sát hơn A");
  await expect(changes.nth(1)).toContainText("A bám lưới sát hơn B");
  await expect(card).toContainText("So B với A trong cùng ô");
  await expect(card).toContainText("giữ độ nhún");
  await expect(card).not.toContainText("808");
  await card.screenshot({path:info.outputPath("opposite.png")});
});

test("PC MIDI đổi phía không nhất thiết sát lưới hơn @pc",async({page,server})=>{
  await page.goto(server.url+"/studio/analyze");
  const desk=page.locator(".inspection14");
  await desk.locator(":scope > summary").press("Enter");
  await desk.getByLabel("Nguồn A").setInputFiles(midi([55,65]));
  await desk.getByText("Đo A",{exact:true}).press("Enter");
  await desk.getByLabel("Bản sửa B").setInputFiles(midi([65,55]));
  await desk.getByLabel(/Cùng dự án/).check();
  await desk.getByText("So A với B").press("Enter");
  await desk.locator(".timing151 summary").press("Enter");
  const changes=desk.getByRole("list",{name:"Thay đổi vị trí theo ô nhịp"});
  await expect(changes.getByText(/Hai bản cách lưới như nhau/)).toHaveCount(2);
  await expect(changes).not.toContainText("sát hơn");
});
