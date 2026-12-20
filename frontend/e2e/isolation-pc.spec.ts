import { expect } from "@playwright/test";
import { test } from "./server";
import { fixture } from "./coach-flow";

for (const change of ["genre", "profile", "project", "pending"])
  test(
    "Review isolation " + change,
    { tag: "@pc" },
    async ({ page, server }) => {
      const errors: string[] = [];
      page.on("pageerror", (e) => errors.push(e.message));
      page.on("request", (r) => {
        if (/^https?:/.test(r.url()) && !r.url().startsWith(server.url + "/"))
          errors.push("external");
      });
      await page.goto(server.url + "/studio/analyze");
      const ui = page.locator(".mixCoach");
      const label = (s: string) => ui.getByLabel(s, { exact: true });
      await ui.getByText(/Ghi nhớ trên máy/).click();
      await label("Hồ sơ Coach").fill("B");
      await label("Dự án học").fill("First");
      await ui.getByText("Lưu mục tiêu và bài ôn").click();
      await label("Hồ sơ Coach").fill("A");
      await ui.getByText(/Nộp bài · MIDI/).click();
      const midi = label("Bài MIDI");
      await midi.setInputFiles({
        name: "private.mid",
        mimeType: "audio/midi",
        buffer: Buffer.from(
          "4d546864000000060000000101e04d54726b00000015189024530c8024008e749024530c80240000ff2f00",
          "hex",
        ),
      });
      let sends = 0;
      await page.route("**/studio-review?*", async (route) => {
        sends++;
        const response = await route.fetch();
        if (change === "pending") await new Promise((r) => setTimeout(r, 550));
        await route.fulfill({ response });
      });
      const submitted = page.waitForRequest((r) =>
        r.url().includes("/studio-review?"),
      );
      await ui.getByText("Kiểm tra bài", { exact: true }).click();
      await submitted;
      const hits = ui.locator(".coachRows");
      if (change !== "pending") await expect(hits).toContainText("25.00 ms");
      if (change === "genre") {
        const before = await hits.innerText();
        await label("Thể loại (tùy chọn)").fill("RnB");
        await expect(midi).toHaveValue(/private.mid/);
        await expect(ui).toContainText("snare");
        expect(await hits.innerText()).toEqual(before);
        expect(sends).toBe(1);
      } else {
        if (change === "project") await label("Dự án học").fill("Next");
        else {
          await label("Hồ sơ Coach").fill("B");
          await ui.getByText("Mở hồ sơ", { exact: true }).click();
        }
        await page.unrouteAll({ behavior: "wait" });
        await expect(hits).toHaveCount(0);
        if (!(await midi.count())) await ui.getByText(/Nộp bài · MIDI/).click();
        await expect(midi).toHaveValue("");
      }
      expect(errors).toEqual([]);
    },
  );
test(
  "Profile clears audio attachments",
  { tag: "@pc" },
  async ({ page, server }) => {
    await page.goto(server.url + "/studio/analyze");
    const audio = page.getByLabel("Chọn âm thanh");
    await audio.setInputFiles(fixture(true));
    await page.getByText(/Ghi nhớ trên máy/).click();
    await page.getByLabel("Hồ sơ Coach").fill("A");
    await page.getByLabel("Dự án học").fill("First");
    await page.getByLabel("Hồ sơ Coach").fill("B");
    await expect(audio).toHaveValue("");
  },
);
