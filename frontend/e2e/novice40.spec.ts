import {expect} from "@playwright/test";
import {test} from "./server";

test("PC novice gets from a first question to a revised song next day @pc",async({page,server},info)=>{
  test.setTimeout(60000);
  const errors:string[]=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("console",m=>{if(m.type()==="error")errors.push(m.text())});
  await page.route("**/*",r=>{
    if(new URL(r.request().url()).origin===server.url)return r.continue();
    errors.push("external");return r.abort();
  });
  await page.clock.setFixedTime(new Date("2026-12-23T10:00:00+07:00"));
  await page.goto(server.url+"/studio/analyze");
  const box=page.getByLabel("Câu hỏi cho Coach");
  await box.fill("em chưa biết gì");
  await box.press("Enter");
  const answer=page.locator(".mixCoach article");
  await answer.getByRole("link",{name:/Làm bài nhạc đầu tiên/}).click();
  const ui=page.locator(".songDesk");
  const open=async()=>{
    await ui.getByLabel("Hồ sơ làm nhạc").fill("Kiểm thử");
    await ui.getByLabel("Tên bài",{exact:true}).fill("Vòng đầu tiên");
    await ui.getByText("Tạo hoặc mở bài").click();
  };
  await open();
  await ui.getByRole("button",{name:/3\. Groove/}).click();
  await ui.getByRole("button",{name:/Nghe A\/B/}).click();
  await ui.getByText("A · Bản đầu",{exact:true}).click();
  await ui.getByText("Dừng nghe",{exact:true}).click();
  await ui.getByText(/Nộp bài · MIDI/).click();
  for(const offset of [24,12]){
    const buffer=Buffer.from("4d546864000000060000000101e04d54726b00000015189024530c8024008e749024530c80240000ff2f00","hex");
    buffer[22]=offset;
    await ui.getByLabel("Bài MIDI").setInputFiles({name:"exercise.mid",mimeType:"audio/midi",buffer});
    await ui.getByText("Kiểm tra bài",{exact:true}).click();
    await expect(ui.getByRole("button",{name:"Nghe minh họa nốt và mốc đích"})).toBeVisible();
    await ui.getByText("Chưa rõ · lần nghe này").click();
    await expect(ui).toContainText("Đảo thứ tự nghe");
    await ui.getByText("Ghi lần đo vào nhật ký").click();
    await ui.getByText("Chọn bản sửa để đo lại").click();
    await expect(ui.getByLabel("Bài MIDI")).toBeFocused();
  }
  await expect(ui.locator(".measureCard")).toContainText("25 ms → 12.5 ms");
  await ui.getByText("Giữ B",{exact:true}).click();
  await ui.getByText("Lưu dở").click();
  await expect(ui.getByText("Đã lưu bản 1")).toBeVisible();
  await page.clock.setFixedTime(new Date("2026-12-24T14:00:00+07:00"));
  await page.reload();await open();
  await expect(ui).toContainText("Chặng 3/10");
  await expect(ui.getByLabel("Quyết định nghe")).toHaveValue(/Giữ B/);
  await ui.getByText(/Lịch sử · bản 1 · 2 lần đo/).click();
  await expect(ui).toContainText("12.5 ms");
  await page.screenshot({path:info.outputPath("next-day.png")});
  expect(errors).toEqual([]);
});

test("PC unavailable MiniLM falls back then restores FTS alone @pc",async({page,server})=>{
  test.skip(Boolean(process.env.DAW_MINILM),"Needs a process without a configured encoder");
  await page.goto(server.url+"/studio/analyze");
  const box=page.getByLabel("Câu hỏi cho Coach");
  const option=page.getByLabel("Thử xếp hạng MiniLM");
  await option.check();
  await box.fill("EQ là gì");await box.press("Enter");
  const article=page.locator(".mixCoach article");
  await expect(article).toContainText("MiniLM bận hoặc chưa cấu hình");
  await option.uncheck();
  await box.fill("EQ là gì");await box.press("Enter");
  await expect(article).toContainText("FTS5");
  await expect(article).not.toContainText("MiniLM");
});
