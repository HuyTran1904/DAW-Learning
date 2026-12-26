import {test} from "./server";
import {expect} from "@playwright/test";

const base="Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM";
const cases: [string,string,number,number][] = [
  [
    "Em thích R&B, cho em vòng hợp âm 8 ô ở giọng Rê thứ 80 BPM",
    "D",
    8,
    80
  ],
  [
    "Viết vòng hợp âm R&B 4 ô ở giọng Rê thứ nhịp 4/4",
    "D",
    4,
    120
  ],
  [
    "Viết vòng hợp âm R&B 4 ô nhịp ở giọng em 90 bpm",
    "E",
    4,
    90
  ],
  [
    "Đổi từ Rê thứ sang Mi thứ",
    "E",
    4,
    88
  ],
  [
    "Đổi từ 88 BPM sang 95 BPM",
    "D",
    4,
    95
  ],
  [
    "Từ 4 ô lên 8 ô",
    "D",
    8,
    88
  ],
  [
    "Không đổi tempo, chỉ tăng lên 8 ô",
    "D",
    8,
    88
  ],
  [
    "Giờ đổi sang Trap, giữ nguyên 4 ô 88 bpm",
    "D",
    4,
    88
  ],
  [
    "Tăng 5 BPM",
    "D",
    4,
    93
  ],
  [
    "Giảm tempo 10 BPM",
    "D",
    4,
    78
  ],
  [
    "Không phải Rê thứ, em muốn Đô thứ",
    "C",
    4,
    88
  ],
  [
    "Chuyển sang nhịp 6/8",
    "D",
    4,
    88
  ],
  [
    "Đổi sang Đô trưởng và tăng lên 8 ô 95 bpm",
    "C",
    8,
    95
  ]
];
for(const [id,rows] of [cases.slice(0,3),cases.slice(3,8),cases.slice(8)].entries()){
  test("PC fresh and independent edits "+id+" @pc",async({page,server})=>{
    for(const [q,key,bars,tempo] of rows){
      await page.goto(server.url+"/studio/analyze");
      for(const text of id?[base,q]:[q]){
        const input=page.getByLabel("Câu hỏi cho Coach");
        await input.fill(text);
        const reply=page.waitForResponse(r=>r.url().includes("/mix-coach?")&&r.request().method()==="POST");
        await input.press("Enter");
        const a=await (await reply).json();
        await expect(page.locator(".mixCoach article")).toContainText(a.summary);
        if(text===q){
          expect.soft(a.conversation?.composition).toMatchObject({key,bars,tempo,mode:q.includes("trưởng")?"major":"minor",style:q.includes("Trap")?"Trap":"R&B"});
          if(q.includes("6/8"))expect(a.scope).toBe("missing");
        }
      }
    }
  });
}
test("PC revise, audition and invalidate delayed clips @pc",async({page,server},info)=>{
  await page.goto(server.url+"/studio/analyze");
  const ui=page.locator(".mixCoach"), input=ui.getByLabel("Câu hỏi cho Coach");
  for(const t of [base,"Đổi từ Rê thứ sang Mi thứ","Từ 88 lên 95 BPM","Nghe thử"]){
    await input.fill(t);
    const done=page.waitForResponse(r=>r.url().includes("/mix-coach?")&&r.request().method()==="POST");
    await input.press("Enter");
    const a=await (await done).json();
    await expect(ui.locator("article")).toContainText(a.summary);
    if(t==="Nghe thử"){
      await ui.locator("article").screenshot({path:info.outputPath("beforeListen.png")});
      expect(a.conversation.composition).toMatchObject({key:"E",tempo:95,bars:4});
      expect(a.demo_seconds).toBeCloseTo(960/95,4);
      await expect(ui.locator("article")).toContainText("Em · 95 BPM · 4 ô");
      await expect(ui.locator("a[download$='.mid']")).toHaveCount(2);
      await ui.getByRole("button",{name:"B · Ngắt sớm"}).click();
    }
  }
  let release!:()=>void;
  const gate=new Promise<void>(r=>{release=r;});
  await page.route("**/mix-coach?*",async r=>{
    const response=await r.fetch();
    await gate;
    await r.fulfill({response}).catch(()=>{});
  },{times:1});
  await input.fill("Phát thử");
  const req=page.waitForRequest(r=>r.url().includes("/mix-coach?"));
  await input.press("Enter");
  await req;
  try{await input.fill("Tăng 5 BPM");}finally{release();}
  await input.press("Enter");
  await expect(ui.locator("article")).toContainText("Em · 100 BPM");
  await expect(ui.locator("a[download$='.mid']")).toHaveCount(0);
});
