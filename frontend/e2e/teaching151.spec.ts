import {test} from "./server";
import {expect} from "@playwright/test";
import {calibration} from "./signal151";

function drum(k:number,h:number,s:number){
  const tr:number[]=[];
  for(const [pitch,level] of [[36,k],[42,h],[38,s]]){
    tr.push(0,153,pitch,level,120,137,pitch,0);
  }
  tr.push(0,255,47,0);
  return {name:"drums.mid",mimeType:"audio/midi",buffer:Buffer.from([
    ...Buffer.from("MThd"),0,0,0,6,0,0,0,1,1,224,...Buffer.from("MTrk"),0,0,0,tr.length,...tr])};
}

for(const id of ["voices","dynamics","hook"]){
  test("PC independent practice "+id+" @pc",async({page,server},info)=>{
    const trap=id==="dynamics";
    const desk=page.locator(".inspection14");
    await page.goto(server.url+"/studio/analyze");
    await desk.locator(":scope > summary").press("Enter");
    await desk.getByLabel("Bài thực hành").selectOption(id);
    const a=trap?drum(70,85,90):calibration(2);
    await desk.getByLabel("Nguồn A").setInputFiles(a);
    await desk.getByText("Đo A",{exact:true}).press("Enter");
    await expect(desk).toContainText("Ghi dự đoán");
    if(trap)await desk.getByLabel(/Tôi xác nhận kênh 10/).check();
    await desk.getByLabel(/Dự đoán trước khi nghe/).fill(trap?"Kick rõ ở phách đầu":"Nghe lại ô đầu sau cân mức");
    await desk.getByText("Đo A",{exact:true}).press("Enter");
    await desk.getByText("Chưa nghe ra",{exact:true}).press("Enter");
    await expect(desk.locator(".study151 p")).toHaveCount(2);
    async function compare(b:typeof a){
      await desk.getByLabel("Bản sửa B").setInputFiles(b);
      await desk.getByLabel(/Cùng dự án/).check();
      await desk.getByText("So A với B").press("Enter");
      await desk.getByLabel(/Tôi đã so cùng mốc/).check();
    }
    if(trap){
      await compare(drum(84,76,86));
      await expect(desk).toContainText("So lại snare");
      await expect(desk.locator(".study151")).toContainText("snare -4");
      await desk.getByLabel(/Bạn đổi gì/).fill("Sai snare");
      await expect(desk.getByText("Tự thử đoạn C")).toBeDisabled();
    }
    const reduced=calibration(1);
    if(id==="voices")reduced.buffer.writeInt16LE(0,2046);
    await compare(trap?drum(84,76,90):reduced);
    if(trap)await expect(desk).toContainText("Snare và vị trí không đổi");
    else await desk.getByLabel("Cân RMS khi nghe").check();
    await desk.locator(".study151").screenshot({path:info.outputPath(id+".png")});
    await desk.getByLabel(/Bạn đổi gì/).fill(trap?"Giữ độ nhún, chỉ thay lực":"Đảo thứ tự, giữ A nếu mất điểm nhấn");
    await desk.getByText("Tự thử đoạn C").press("Enter");
    await desk.getByLabel("Đoạn C").setInputFiles(a);
    if(trap)await desk.getByLabel(/Tôi xác nhận kênh 10/).check();
    await desk.getByText("Đo C").press("Enter");
    await expect(desk).toContainText("trùng A hoặc B");
    const c=calibration(3);c.buffer.writeInt16LE(100,5000);
    await desk.getByLabel("Đoạn C").setInputFiles(trap?drum(72,80,92):c);
    if(trap)await desk.getByLabel(/Tôi xác nhận kênh 10/).check();
    await desk.getByText("Đo C").press("Enter");
    await desk.getByLabel(/Đoạn C khác gì/).fill("Chọn giữ nốt ở ô này vì nghe còn rõ");
    await desk.getByText("Lưu lượt tự nhận xét vào sổ trên máy").press("Enter");
    await desk.getByLabel("Tên hồ sơ kèm mã nếu có").fill("Lan #151");
    await desk.getByText(/Sổ luyện tập trên máy/).press("Enter");
    await desk.getByText("Bật lưu sổ").press("Enter");
    await desk.getByText(/Ghi lượt A/).press("Enter");
    await expect(desk).toContainText("Đã ghi tự nhận xét");
    await desk.getByText("Tắt lưu sổ").press("Enter");
    await expect(desk.getByText("Bật lưu sổ")).toBeVisible();
    await page.reload();
    await page.getByText("Chọn bài tiếp theo từ sổ trên máy").press("Enter");
    for(const name of ["Lan #151","Mai #151"]){
      await page.getByLabel("Tên hồ sơ kèm mã nếu có").fill(name);
      await page.getByText(/Sổ luyện tập trên máy/).press("Enter");
      await expect(page.getByText("Bật lưu sổ")).toBeVisible();
      await expect(page.getByText("Xem và quản lý 1 lượt")).toHaveCount(name==="Lan #151"?1:0);
    }
  });
}

test("PC manual practice without export and switch @pc",async({page,server})=>{
  await page.goto(server.url+"/studio/analyze");
  const desk=page.locator(".inspection14");
  await desk.locator(":scope > summary").press("Enter");
  await desk.getByLabel("Bài thực hành").selectOption("hook");
  await desk.getByText(/Chưa xuất được tệp/).press("Enter");
  for(const step of ["A · Nghe bản gốc","B · Sửa trên bản sao","Tự giải thích","Tự thử C"]){
    await desk.locator("textarea").fill("Ghi lại mốc tự nghe");
    await desk.getByText(step,{exact:true}).press("Enter");
  }
  await expect(desk.getByLabel(/Đoạn C khác gì/)).toBeVisible();
  await desk.getByLabel("Bài thực hành").selectOption("voices");
  await expect(desk.getByLabel("Nguồn A")).toBeVisible();
  await expect(desk.getByLabel(/Đoạn C khác gì/)).toHaveCount(0);
});

test("PC confirmed Trap velocities and Gemini preview stay aligned @pc",async({page,server},info)=>{
  const desk=page.locator(".inspection14");
  await page.goto(server.url+"/studio/analyze");
  await page.getByRole("button",{name:"Gemini · gia sư",exact:true}).press("Enter");
  await desk.locator(":scope > summary").press("Enter");
  await desk.getByLabel("Bài thực hành").selectOption("dynamics");
  await desk.getByLabel("Nguồn A").setInputFiles(drum(65,93,91));
  await desk.getByLabel(/Dự đoán trước khi nghe/).fill("Tôi chú ý vào tiếng đầu ô");
  await desk.getByText("Đo A",{exact:true}).press("Enter");
  await expect(desk).toContainText("Xác nhận ánh xạ");
  await desk.getByLabel(/Tôi xác nhận kênh 10/).check();
  await desk.getByText("Đo A",{exact:true}).press("Enter");
  const revisions=new Set<string>();
  for(const level of [85,91]){
    await desk.getByLabel("Bản sửa B").setInputFiles(drum(81,79,level));
    await desk.getByLabel(/Cùng dự án/).check();
    await desk.getByText("So A với B").press("Enter");
    const delta=level===85?"snare -6":"snare +0";
    await expect(desk.locator(".study151")).toContainText(delta);
    const pre=desk.locator("pre").last();
    if(!await pre.isVisible())await desk.locator(".tutor15 details summary").last().press("Enter");
    const text=await pre.innerText();
    expect(text).toContain(delta);
    expect(text).not.toMatch(/drums.mid|dịch riêng|808|Tôi chú ý/);
    revisions.add(JSON.parse(text).revision);
    await desk.getByLabel(/Tôi đã so cùng mốc/).check();
    await desk.getByLabel(/Bạn đổi gì/).fill("Tự kiểm độ nhún");
    const transfer=desk.getByText("Tự thử đoạn C");
    if(level===91)await expect(transfer).toBeEnabled();
    else await expect(transfer).toBeDisabled();
    await desk.locator(".study151").screenshot({path:info.outputPath("vel-"+level+".png")});
  }
  expect(revisions.size).toBe(2);
});
