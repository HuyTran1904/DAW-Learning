import {expect} from "@playwright/test"
import {test} from "./server"

test("five turns and isolated PC memory",{tag:"@pc"},async({page,server})=>{
 await page.goto(server.url+"/studio/analyze")
 const coach=page.locator(".mixCoach")
 const button=(name:string)=>coach.getByRole("button",{name,exact:true}).click()
 for(const [q,fragment] of [["Bass của em nghe chậm dù đúng BPM","tempo"],["Em đang làm R&B","pocket"],["Em có cần quantize hết không?","một nốt"],["Em vừa sửa, nghe bản B giúp em","căn"],["Hôm sau em ôn gì?","ngày"]]){
 await coach.getByLabel("Câu hỏi cho Coach").fill(q)
 await button("Hỏi Coach")
 await expect(coach.locator("article")).toContainText(fragment)
 }
 await coach.getByText(/Ghi nhớ trên máy ·/).click()
 await coach.getByLabel("Hồ sơ Coach").fill("An")
 await coach.getByLabel("Dự án học").fill("Bass")
 await coach.getByLabel("Mục tiêu buổi học").fill("Nghe bass")
 await button("Lưu mục tiêu và bài ôn")
 await coach.getByLabel("Hồ sơ Coach").fill("Bình")
 await button("Mở hồ sơ")
 await expect(coach.getByLabel("Mục tiêu buổi học")).toHaveValue("")
 await coach.getByLabel("Hồ sơ Coach").fill("An")
 await button("Mở hồ sơ")
 await expect(coach.getByLabel("Mục tiêu buổi học")).toHaveValue("Nghe bass")
 await button("Xóa dữ liệu dự án")
 await button("Mở hồ sơ")
 await expect(coach.getByLabel("Mục tiêu buổi học")).toHaveValue("")
})
