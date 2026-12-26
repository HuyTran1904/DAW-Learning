import {expect} from "@playwright/test"
import {test} from "./server"
import {fixture} from "./coach-flow"

test("restore scoped Coach JSON and cross-tab file isolation",{tag:"@pc"},async({page,server,context},info)=>{
 const second=await context.newPage()
 const url=server.url+"/studio/analyze"
 const errors:string[]=[]
 for (const tab of [page,second]) {
  tab.on("pageerror",e=>errors.push(e.message))
  tab.on("request",req=>{if(req.url().startsWith("http")&&!req.url().startsWith(server.url+"/"))errors.push("external request")})
  await tab.goto(url)
 }
 const first=page.locator(".mixCoach")
 const other=second.locator(".mixCoach")
 for (const ui of [first,other]){
   await ui.getByText(/Ghi nhớ trên máy ·/).click()
   await ui.getByLabel("Hồ sơ Coach").fill(ui===first?"One":"Two")
   await ui.getByLabel("Dự án học").fill("Track")
 }
 await first.getByLabel("Mục tiêu buổi học").fill("Tập bass và kick")
 await first.getByLabel("Bài ôn và ngày hẹn").fill("So kick với bass")
 await first.getByText("Lưu mục tiêu và bài ôn").click()
 const download=page.waitForEvent("download")
 await first.getByText("Sao lưu",{exact:true}).click()
 const path=info.outputPath("original-goals.json")
 await (await download).saveAs(path)
 await other.getByLabel("Khôi phục").setInputFiles(path)
 await expect(other).toContainText("sai hồ sơ")
 await expect(other.getByLabel("Mục tiêu buổi học")).toHaveValue("")
 await first.getByText("Xóa dữ liệu dự án").click()
 await first.getByLabel("Khôi phục").setInputFiles(path)
 await expect(first.getByLabel("Bài ôn và ngày hẹn")).toHaveValue("So kick với bass")
 await first.getByText("Lưu mục tiêu và bài ôn").click()
 await page.getByLabel("Chọn âm thanh").setInputFiles(fixture(true))
 await first.getByText("Hỏi Coach",{exact:true}).click()
 await expect(first).toContainText("triệt tiêu hoàn toàn")
 await other.getByLabel("Câu hỏi cho Coach").fill("mono tại giây 4")
 await other.getByText("Hỏi Coach",{exact:true}).click()
 await expect(other.locator("article")).toContainText("Chưa có")
 await expect(other.getByRole("button",{name:"A · Mono"})).toHaveCount(0)
 await context.setOffline(true)
 await first.getByText("Hỏi Coach",{exact:true}).click()
 await expect(first).toContainText("Kiểm tra kết nối")
 await context.setOffline(false)
 await first.getByText("Hỏi Coach",{exact:true}).click()
 await expect(first).toContainText("triệt tiêu hoàn toàn")
 await second.close()
 expect(errors).toEqual([])
})
