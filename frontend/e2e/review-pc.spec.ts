import { capturePrefix } from "./capture-path";
import { expect } from "@playwright/test";
import { test } from "./server";
import { fixture } from "./coach-flow";
test(
  "multi bar MIDI and stem review",
  { tag: "@pc" },
  async ({ page, server }) => {
    await page.goto(server.url + "/studio/analyze");
    const coach = page.locator(".mixCoach");
    const click = (s: string) => coach.getByText(s, { exact: true }).click();
    await coach.getByText(/Nộp bài · MIDI/).click();
    const bytes = Buffer.from(
      "4d546864000000060000000101e04d54726b00000015189024530c8024008e749024530c80240000ff2f00",
      "hex",
    );
    await coach
      .getByLabel("Bài MIDI")
      .setInputFiles({
        name: "two-bars.mid",
        mimeType: "audio/midi",
        buffer: bytes,
      });
    await click("Kiểm tra bài");
    await expect(coach.locator(".coachRows")).toContainText("Ô 2");
    await expect(coach.locator(".coachRows")).toContainText("25.00 ms");
    await coach.getByRole("button",{name:/Nghe nốt 1 tại/}).click();
    await coach.locator(".coachRows button").first().click();
    await click("So hai MIDI");
    for(const label of ["Bài MIDI","Mẫu MIDI đích"]){
      await coach.getByLabel(label).setInputFiles({name:"two-bars.mid",mimeType:"audio/midi",buffer:bytes});
    }
    await coach.getByLabel("Hai tệp cùng mốc xuất").check();
    await click("Kiểm tra bài");
    await expect(coach).toContainText("2/2 đích");
    await click("Giọng đơn và MIDI");
    const wav=Buffer.alloc(44+32000);
    fixture(false).buffer.copy(wav,0,0,44);
    wav.writeUInt32LE(32036,4);wav.writeUInt16LE(1,22);wav.writeUInt32LE(32000,28);
    wav.writeUInt16LE(2,32);wav.writeUInt32LE(32000,40);
    for(let i=0;i<16000;i++)wav.writeInt16LE(Math.round(6000*Math.sin(2*Math.PI*i*440/16000)),44+2*i);
    await coach.getByLabel("Giọng đơn WAV").setInputFiles({name:"voice.wav",mimeType:"audio/wav",buffer:wav});
    await coach.getByLabel("Mẫu MIDI đích").setInputFiles({name:"reference.mid",mimeType:"audio/midi",buffer:Buffer.from("4d546864000000060000000101e04d54726b0000000d00904550874080450000ff2f00","hex")});
    await coach.getByLabel("Hai tệp cùng mốc xuất").check();
    await click("Kiểm tra bài");
    await expect(coach).toContainText("Ước lượng được 1/1");
    await click("Kick và bass");
    await coach.getByLabel("Stem kick").setInputFiles(fixture(false));
    await coach.getByLabel("Stem bass").setInputFiles(fixture(true));
    await coach.getByLabel("Hai stem cùng mốc xuất").check();
    await click("Kiểm tra bài");
    await click("Ghép");
    await expect(coach).toContainText("Đang nghe Ghép");
    await click("Dừng nghe");
    await coach.screenshot({
      path: capturePrefix("road33") + "stem.png",
    });
    await click("Verse và hook");
    await coach.getByLabel("Bản phối WAV").setInputFiles(fixture(true));
    await click("Kiểm tra bài");
    await expect(coach).toContainText("Hook trừ verse");
  },
);
