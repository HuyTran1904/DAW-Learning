import {test} from "./server";
import {expect} from "@playwright/test";

test("Welch peaks match full PCM24 spectrum @pc",async({page,server})=>{
  await page.goto(server.url+"/studio/analyze");
  // Independent full scipy.signal.welch maxima. Never play the tones.
  for(const [sr,f,g,hz,db] of [[48000,6000,440,6000,-23.419],[48000,12000,0,12000,-23.419],
    [44100,5000,440,4995.703,-23.952],[48000,1001,8000,996.094,-24.412],[48000,0,0,0,0]]){
    const b=Buffer.alloc(44+sr*6);
    b.write("RIFF"); b.writeUInt32LE(b.length-8,4); b.write("WAVEfmt ",8);
    b.writeUInt32LE(16,16); b.writeUInt16LE(1,20); b.writeUInt16LE(1,22);
    b.writeUInt32LE(sr,24); b.writeUInt32LE(sr*3,28); b.writeUInt16LE(3,32);
    b.writeUInt16LE(24,34); b.write("data",36); b.writeUInt32LE(sr*6,40);
    for(let i=0;i<sr*2;i++){
      const x=i*2*Math.PI/sr;
      b.writeIntLE(Math.floor(2**23*(.4*Math.sin(x*f)+.04*Math.sin(x*g))),44+i*3,3);
    }
    await page.locator("input[type=file]").setInputFiles({name:f+".wav",buffer:b,mimeType:"audio/wav"});
    await page.getByText("Đo âm thanh",{exact:true}).click();
    const peak=page.getByTestId("welch-peak");
    await expect(peak).toBeVisible();
    if(!f){await expect(peak).toContainText("Im lặng");continue}
    const [,h,d]=(await peak.innerText()).split(" · ");
    expect(Math.abs(parseFloat(h)-hz)).toBeLessThanOrEqual(sr/4096);
    expect(Math.abs(parseFloat(d)-db)).toBeLessThanOrEqual(1);
    await expect(page.getByRole("img",{name:"Phổ Welch"})).toContainText(h);
  }
});
