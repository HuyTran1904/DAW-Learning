import {expect} from "@playwright/test";
import {test} from "./server";

test("PC Coach model switch warns before a large automatic load and never starts it @pc",async({page,server},info)=>{
  let requested=0;
  page.on("request",r=>{if(r.url().includes("/mix-coach?"))requested++});
  await page.goto(server.url+"/studio/analyze");
  const ui=page.locator(".mixCoach");
  const local=ui.getByLabel("Dùng Ollama trên máy");
  await expect(local).not.toBeChecked();
  await local.check();
  const model=ui.getByRole("combobox",{name:"Mô hình",exact:true});
  const device=ui.getByRole("combobox",{name:"Thiết bị",exact:true});
  await expect(device).toHaveValue("auto");
  await model.selectOption("qwen3:8b-q4_K_M");
  const note=ui.getByText(/8B cần nhiều bộ nhớ/);
  await expect(note).toBeVisible();
  await note.scrollIntoViewIfNeeded();
  await page.screenshot({path:info.outputPath("placement.png")});
  await ui.getByRole("button",{name:"Dùng 8B trên CPU"}).click();
  await expect(device).toHaveValue("cpu");
  await expect(model).toHaveValue("qwen3:8b-q4_K_M");
  await expect(note).not.toBeVisible();
  await ui.getByRole("button",{name:"Cấu hình 4.0"}).click();
  await expect(model).toHaveValue("qwen2.5:0.5b");
  await local.uncheck();
  await expect(device).not.toBeVisible();
  expect(requested).toBe(0);
});
