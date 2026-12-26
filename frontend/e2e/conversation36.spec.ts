import { expect } from "@playwright/test";
import { test } from "./server";
import { fixture } from "./coach-flow";

test("PC carries a musical idea across topics, forgets attachments, saves only a chosen sketch @pc",async({page,server},info)=>{
  const requests: number[]=[];
  page.on("request",r=>{
    if (r.url().includes("/mix-coach?")) requests.push(Number(new URL(r.url()).searchParams.get("size")));
  });
  await page.goto(server.url+"/studio/analyze");
  const ui=page.locator(".mixCoach");
  const input=ui.getByLabel("Câu hỏi cho Coach");
  const button=(name:string)=>ui.getByRole("button",{name,exact:true});
  const article=ui.locator("article");
  const ask=async(text:string,check:string)=>{
    await input.fill(text);
    await input.press("Enter");
    await expect(article).toContainText(check);
  };
  const profile=async()=>{
    await ui.getByText(/Ghi nhớ trên máy ·/).click();
    await ui.getByLabel("Hồ sơ Coach").fill("Học vòng");
    await ui.getByLabel("Dự án học").fill("Loại nhạc");
  };
  await profile();
  await page.getByLabel("Chọn âm thanh").setInputFiles(fixture(true));
  await ask("Làm R&B 4 ô Rê thứ","Dm");
  await ask("cho dễ đánh hơn","hai nốt");
  await ask("đổi sang 8 ô","8 ô");
  await ask("thử nghe","Ngân dài");
  await button("A · Ngân dài").click();
  await article.screenshot({path:info.outputPath("loop.png")});
  await button("Thử nghe giấu đáp án").click();
  await expect(article.locator(".listeningComparison")).not.toContainText("Ngân dài");
  await ask("giờ làm trống","kick");
  await ask("quay lại hợp âm","8 ô");
  await expect(article).toContainText("Dm");
  expect(requests).toEqual([0,0,0,0,0,0]);
  await button("Thêm vòng vào bản nháp").click();
  await button("Lưu mục tiêu và bài ôn").click();
  expect(await page.evaluate(()=>JSON.stringify(localStorage))).not.toContain("cho dễ đánh hơn");
  await page.reload();
  await profile();
  await button("Mở hồ sơ").click();
  await button("Tập tiếp vòng hợp âm").click();
  await expect(article).toContainText("8 ô");
  await expect(article).toContainText("hai nốt");
  await button("Cuộc trò chuyện mới").click();
  await ask("thử nghe","Chưa");
  await expect(article.locator(".listeningComparison")).toHaveCount(0);
});

test("PC a new WAV clears the old marker after a Pattern question @pc",async({page,server})=>{
  await page.goto(server.url+"/studio/analyze");
  const ui=page.locator(".mixCoach"), input=ui.getByLabel("Câu hỏi cho Coach");
  const file=page.getByLabel("Chọn âm thanh");
  const send=async(text:string)=>{await input.fill(text);await input.press("Enter");await ui.locator("article").waitFor()};
  await file.setInputFiles(fixture(true));
  await send("Mono từ giây 4 đến giây 4,5");
  await expect(ui.locator("article")).toContainText("4.000");
  await send("Cách tạo Pattern 2 trong FL Studio?");
  await expect(ui.locator("article")).toContainText("Pattern");
  await file.setInputFiles(fixture(false));
  await expect(ui.locator("article")).toHaveCount(0);
  await send("Tại sao lại như vậy?");
  await expect(ui.locator("article")).not.toContainText("4.000");
  await expect(ui.locator("article")).not.toContainText("Đo trên tệp");
});