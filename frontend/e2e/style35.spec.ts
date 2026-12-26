import { expect } from "@playwright/test";
import { test } from "./server";

test(
  "PC listening criteria stay separate from measurements",
  { tag: "@pc" },
  async ({ page, server }, info) => {
    const errors: string[] = [];
    const queries: unknown[] = [];
    let uploads = 0;
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("request", (r) => {
      if (r.url().startsWith("http") && !r.url().startsWith(server.url + "/"))
        errors.push("external");
      if (r.url().endsWith("/review-guidance")) queries.push(r.postDataJSON());
      if (r.url().includes("/studio-review?")) uploads++;
    });
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(server.url + "/studio/analyze");
    const ui = page.locator(".mixCoach");
    const genre = ui.getByLabel("Thể loại (tùy chọn)");
    await genre.fill("Trap");
    await ui.getByText(/Nộp bài · MIDI/).click();
    await ui
      .getByLabel("Bài MIDI")
      .setInputFiles({
        name: "private.mid",
        mimeType: "audio/midi",
        buffer: Buffer.from(
          "4d546864000000060000000101e04d54726b00000015189024530c8024008e749024530c80240000ff2f00",
          "hex",
        ),
      });
    await ui.getByText("Kiểm tra bài", { exact: true }).click();
    const readings = ui.locator(".readingSet");
    await readings.locator("summary").click();
    await expect(readings.getByText("Lực nhấn MIDI")).toBeVisible();
    const measured = await readings.innerText();
    const card = ui.locator(".styleStudy");
    await expect(card).toContainText("Trap");
    await card.getByText("Chưa rõ").click();
    await expect(card).toContainText("Rút ngắn");
    await card.screenshot({ path: info.outputPath("style.png") });
    for (const [g, f] of [
      ["RnB", "R&B"],
      ["Modern Pop", "Pop"],
    ]) {
      await genre.fill(g);
      await expect(card).toContainText("Nghe theo phong cách · " + f);
      await expect(card).not.toContainText("Rút ngắn");
      expect(await readings.innerText()).toBe(measured);
      expect(queries.at(-1)).toEqual({ kind: "groove", genre: g });
    }
    await readings.locator("summary").click();
    await expect(ui.locator(".coachRows")).toContainText("25.00 ms");
    expect(uploads).toBe(1);
    await ui.getByText("Bè MIDI", { exact: true }).click();
    await ui.getByLabel("Giọng của bài").selectOption("C major");
    const chord = Buffer.from(
      "4d546864000000060000000101e04d54726b0000001d00903c5000904050009043508360803c00008040000080430000ff2f00",
      "hex",
    );
    await ui
      .getByLabel("Bài MIDI")
      .setInputFiles({
        name: "triad.mid",
        mimeType: "audio/midi",
        buffer: chord,
      });
    await ui.getByText("Kiểm tra bài", { exact: true }).click();
    await expect(ui.locator(".coachRows")).toContainText("bậc I");
    await ui.getByLabel("Giọng của bài").selectOption("");
    await expect(ui.locator(".coachRows")).toHaveCount(0);
    expect(errors).toEqual([]);
  },
);
