import {expect} from "@playwright/test";
import {test} from "./server";

if(process.env.DAW_FL_CONTROLS_PREVIEW==="1"){
  test("PC FL controls resolve to the correct section without audio @pc",async({page,server},info)=>{
    await page.goto(server.url+"/studio/analyze");
    const coach=page.locator(".mixCoach");
    const input=coach.getByLabel("Câu hỏi cho Coach");
    const article=coach.locator("article");
    for(const [key,question] of [
      ["fl-playlist","Em định đặt mốc trong Playlist để nhớ chỗ đó khi thu lại, bắt đầu ở đâu?"],
      ["fl-piano","Dịch nốt sớm hơn trong Piano roll có đổi độ dài không?"],
      ["fl-quant","Em muốn nốt gần lưới hơn trong Quantizer, chỉnh Start time thế nào?"],
      ["fl-quant-zone","Sensitivity trong Quantizer ảnh hưởng nốt gần lưới ra sao?"],
    ]){
      await input.fill(question);
      const done=page.waitForResponse(r=>r.url().includes("/api/v1/mix-coach?"));
      await input.press("Enter");
      const response=await done;
      expect(response.ok()).toBe(true);
      const answer=await response.json();
      expect(answer.sources[0]?.id.split(":")[0]).toBe(key);
      const action:Record<string,string>={"fl-playlist":"Alt+T","fl-piano":"thân nốt","fl-quant":"Start time","fl-quant-zone":"Sensitivity"};
      expect(answer.next_action).toContain(action[key]);
      expect(answer.observations).toEqual([]);
      expect(answer.verify).not.toBe("");
      await expect(article).toContainText(answer.summary);
      await expect(article.locator("a[href*='image-line.com']").first()).toBeAttached();
      await article.screenshot({path:info.outputPath(key+".png")});
    }
  });
}
