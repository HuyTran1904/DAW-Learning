import {expect, test} from "@playwright/test";

test("PC Edge smoke uses headless software rendering @pc",async({browser,page})=>{
  const cdp=await browser.newBrowserCDPSession();
  const {arguments:args}=await cdp.send("Browser.getBrowserCommandLine");
  expect(args.some(arg=>/^--headless(?:=|$)/.test(arg))).toBe(true);
  expect(args).toContain("--disable-gpu");
  const {gpu}=await cdp.send("SystemInfo.getInfo");
  expect(gpu.featureStatus?.gpu_compositing).not.toBe("enabled");
  await page.setContent("<main>Kiểm thử cục bộ</main>");
  await expect(page.getByRole("main")).toBeVisible();
  console.log("Edge",browser.version(),"headless, GPU compositing",gpu.featureStatus?.gpu_compositing);
});
