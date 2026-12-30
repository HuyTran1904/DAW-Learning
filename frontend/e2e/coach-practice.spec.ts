import { test } from "./server";
import { expect, type Page, type Locator } from "@playwright/test";
import { wave24 } from "../src/pcm10";
import { randomUUID } from "node:crypto";

function wave(level = 0.2, silent = 0) {
  const samples = new Float32Array(44100 * 65);
  for (let i = silent * 44100; i < samples.length; i++)
    samples[i] = level * Math.sin((2 * Math.PI * 250 * i) / 44100);
  return {
    name: "local.wav",
    mimeType: "audio/wav",
    buffer: Buffer.from(wave24([samples], 44100)),
  };
}
const notes = {
  take: "Giữ B",
  region: "0:20",
  level: "Đã cân mức",
  wins: "thoáng",
  cost: "mỏng",
  material: "Tự thu",
  source: "tự thu",
  credit: "riêng",
  stemPlan: "Không hẹn",
};
const trial = {
  scope: "Giữ rộng",
  versionC: "bản thử",
  changeC: "rút đuôi vang",
  resultC: "rõ hơn",
  changed: "0:25",
  side: "mất chiều sâu",
  control: "0:42",
  after: "Quay lại B",
  why: "giữ độ rộng",
  vocal: "mix",
  instrumental: "tập",
  vocalTest: "Mở được",
  instrumentalTest: "Mở được",
};
const headers = { "x-classroom": "1" };
async function book(page: Page, url: string, profile = "first") {
  for (let i = 0; i < 2; i++) {
    const response = await page.request.post(url + "/api/v1/projects16/save", {
      headers,
      data: {
        profile,
        project: "pop",
        kind: "brief",
        linked: false,
        operation: randomUUID(),
        revision: i,
        data: {
          stage: 4,
          pads: [0, 1, 0, 1],
          waves: [],
          answers: Object.entries(i ? { ...notes, ...trial } : notes).map(
            ([key, value]) => ({ key, value }),
          ),
        },
      },
    });
    expect(response.ok()).toBe(true);
  }
}
async function open(page: Page, profile: string) {
  const ui = page.locator(".work16");
  if (await ui.getByText("Đổi dự án").count())
    await ui.getByText("Đổi dự án").click();
  await ui.getByLabel("Hồ sơ làm nhạc").fill(profile);
  await ui.getByLabel("Tên dự án").fill("pop");
  await ui.getByText("Mở hoặc tạo dự án").click();
  await expect(ui).toContainText(profile + " / pop");
  return ui;
}
const save = (ui: Locator) =>
  ui.getByRole("button", { name: "Lưu phiên bản", exact: true });
for (const back of [false, true])
  test(
    "V01 late delivery " + (back ? "ABA failure" : "AB success") + " @pc",
    async ({ page, server }) => {
      await book(page, server.url);
      await book(page, server.url, "other");
      await page.goto(server.url + "/learn/brief");
      const ui = await open(page, "first");
      let release!: () => void, entered!: () => void;
      const gate = new Promise<void>((r) => (release = r)),
        started = new Promise<void>((r) => (entered = r));
      await page.route(
        "**/self/wave?*",
        async (r) => {
          const res = await r.fetch();
          entered();
          await gate;
          await (back ? r.abort() : r.fulfill({ response: res })).catch(
            () => {},
          );
        },
        { times: 1 },
      );
      await ui.getByText("Đối chiếu hai tệp giao trên máy").click();
      await ui
        .locator("details .pick17 input")
        .nth(back ? 1 : 0)
        .setInputFiles(wave());
      await started;
      try {
        await open(page, "other");
        if (back) await open(page, "first");
        await ui.getByLabel("Vì sao giữ").fill("giữ nháp mới");
        await expect(save(ui)).toBeEnabled({ timeout: 1200 });
      } finally {
        release();
      }
      await page.waitForTimeout(250);
      await expect(ui.getByRole("alert")).toHaveCount(0);
      await save(ui).click();
      await expect(ui.getByRole("status")).toContainText("Đã lưu bản 3");
      const result = await page.request.post(
        server.url + "/api/v1/projects16/read",
        {
          headers,
          data: {
            profile: back ? "first" : "other",
            project: "pop",
            kind: "brief",
          },
        },
      );
      const saved = (await result.json()).versions.at(-1).data.answers;
      expect(saved.some((x: { key: string }) => x.key.endsWith("File"))).toBe(
        false,
      );
      expect(saved).toContainEqual({ key: "why", value: "giữ nháp mới" });
    },
  );
async function attach(
  ui: Locator,
  slot: string,
  file: ReturnType<typeof wave>,
) {
  await ui.getByLabel("WAV " + slot, { exact: true }).setInputFiles(file);
  await expect(ui.getByText("Nghe " + slot + " từ mốc")).toBeEnabled();
}
test("V04 zero volume, muted and silent segment @pc", async ({
  page,
  server,
}) => {
  await page.goto(server.url + "/learn/demo");
  const ui = await open(page, "first");
  await attach(ui, "A", wave(0.25, 5));
  await attach(ui, "B", wave(0.4));
  await ui.getByText("Mức nghe và số đo vùng chọn").click();
  const volume = ui.getByLabel("Mức B ·");
  await volume.press("Home");
  const dialog = ui.getByRole("dialog");
  async function round(valid = false) {
    await ui.getByRole("button", { name: "Nghe ẩn tên" }).click();
    for (const i of [1, 2]) {
      await dialog.getByText("Nghe phương án " + i).press("Enter");
      await page.waitForTimeout(520);
    }
    await dialog.getByRole("combobox").selectOption("Chưa phân biệt được");
    await dialog.getByRole("textbox").fill("chưa rõ");
    const reveal = dialog.getByText("Hiện hai bản và ghi vào nháp");
    if (valid) await expect(reveal).toBeEnabled();
    else await expect(reveal).toBeDisabled({ timeout: 900 });
    await page.keyboard.press("Escape");
    await expect(dialog).not.toBeVisible();
  }
  await round();
  await volume.press("End");
  await round();
  await ui.getByLabel("Mốc phát chung").fill("0:10");
  await ui
    .locator("audio")
    .first()
    .evaluate((a) => ((a as HTMLAudioElement).muted = true));
  await round();
  await ui
    .locator("audio")
    .first()
    .evaluate((a) => ((a as HTMLAudioElement).muted = false));
  await round(true);
});

test("V02 V03 choose B, retain on prose edits, reset for stems and require reason for A/C @pc", async ({
  page,
  server,
}) => {
  await book(page, server.url);
  await page.goto(server.url + "/learn/brief");
  const ui = await open(page, "first");
  const pick = ui.getByLabel("Bản giao cuối", { exact: true });
  await expect(pick).toHaveValue("");
  await pick.selectOption("B");
  await ui.getByText("Tôi đã mở và tự kiểm gói B").click();
  await save(ui).click();
  await expect(ui.getByRole("status")).toContainText("Đã lưu bản 3");
  await page.reload();
  await expect(pick).toHaveValue("B");
  await ui.getByLabel("Vì sao giữ").fill("Giữ độ rộng.");
  await expect(ui.getByText("Đã tự kiểm gói B")).toBeVisible();
  await save(ui).click();
  await expect(ui.getByRole("status")).toContainText("Đã lưu bản 4");
  await ui.getByText("1 · Nhận yêu cầu").click();
  await ui.getByLabel("Có hẹn giao").selectOption("Có hẹn");
  await ui.getByText("5 · Thử C và chọn bản giao").click();
  await expect(ui.getByRole("note")).toContainText("stems");
  await ui.getByLabel("Danh sách stems").fill("nhạc, giọng");
  await ui.getByLabel("Mở và ghép").selectOption("Mở được");
  for (const slot of ["A", "C"]) {
    await pick.selectOption(slot);
    const check = ui.getByText("Tôi đã mở và tự kiểm gói " + slot);
    await expect(check).toBeDisabled();
    await ui.getByLabel("Vì sao giao khác").fill("theo yêu cầu mới");
    await check.click();
    await save(ui).click();
    await expect(ui.getByRole("status")).toContainText(
      "Đã lưu bản " + (slot === "A" ? 5 : 6),
    );
  }
  await page.reload();
  await expect(pick).toHaveValue("C");
  await ui.getByText("Tạo vòng sửa từ C").click();
  await expect(ui.getByLabel("Quyết định ban đầu")).toHaveValue("Giữ B");
  await expect(ui.getByText(/Lịch sử · 6/)).toBeVisible();
});

test.describe("project provider boundary", () => {
  test.use({ simulateTeacher: true });
  for (const stale of [false, true])
    test(
      "V11 V12 mock with " +
        (stale ? "replaced WAV" : "private notes") +
        " @pc",
      async ({ page, server }) => {
        await book(page, server.url);
        await page.goto(server.url + "/learn/brief");
        const ui = await open(page, "first");
        await ui.getByText("Coach dự án", { exact: true }).click();
        const coach = ui.locator(".pcCoach");
        await coach.getByLabel("Bạn muốn thay đổi").fill("private-text");
        await coach.getByText("Tiếp · Khoanh vùng").click();
        await coach.getByLabel("Giả thuyết").fill("secret-note");
        await coach.getByText(/AI tùy chọn/).click();
        const preview = page.waitForRequest("**/projects16/preview");
        await coach.getByText("Xem trước khi gửi").click();
        expect((await preview).postDataJSON()).toEqual({
          scene: "voice",
          level: "Từng bước",
          outcome: "",
        });
        const send = coach.getByText("Duyệt dùng hằng ngày và gửi");
        if (!stale) {
          await send.click();
          await expect(coach.locator(".lesson15")).toContainText("Mô phỏng");
          await expect(coach.locator(".lesson15")).toContainText(
            "Bạn nhận ra điểm khác ở đâu?",
          );
        } else {
          let done!: () => void;
          const gate = new Promise<void>((resolve) => (done = resolve));
          const ready = new Promise<void>(
            (resolve) =>
              void page.route("**/teacher15/send", async (route) => {
                const response = await route.fetch();
                expect((await response.json()).lesson).toBeTruthy();
                resolve();
                await gate;
                await route.fulfill({ response }).catch(() => {});
              }),
          );
          await send.click();
          try {
            await ready;
            await coach
              .getByLabel("WAV B", { exact: true })
              .setInputFiles(wave());
            await expect(coach.getByText("Nghe B từ mốc")).toBeEnabled();
          } finally {
            done();
          }
          await expect(coach.locator(".lesson15")).toHaveCount(0);
        }
        await expect(coach.getByLabel("Giả thuyết")).toHaveValue("secret-note");
        await save(ui).click();
        await expect(ui.locator(".workSave").getByRole("status")).toContainText(
          "Đã lưu bản 3",
        );
      },
    );
});

test.describe("reject ungrounded project explanations", () => {
  test.use({ simulateTeacher: "scope" });
  test("V11 preserve local hypotheses and private draft on scope violation @pc", async ({
    page,
    server,
  }) => {
    await book(page, server.url);
    await page.goto(server.url + "/learn/brief");
    const ui = await open(page, "first");
    await ui.getByText("Coach dự án", { exact: true }).click();
    const coach = ui.locator(".pcCoach");
    await coach.getByText("2 · Khoanh vùng").click();
    await coach.getByLabel("Giả thuyết của bạn").fill("Nghe lại câu khác");
    await coach.getByText(/AI tùy chọn/).click();
    await coach.getByText("Xem trước khi gửi").click();
    await coach.getByText("Duyệt dùng hằng ngày và gửi").click();
    await expect(coach.getByRole("status")).toContainText(
      "Đã chuyển về ngoại tuyến",
    );
    await expect(coach.locator(".lesson15")).toHaveCount(0);
    await expect(coach).not.toContainText("tiếng đàn mới");
    await expect(coach).toContainText("Đuôi vang có thể");
    await expect(coach.getByLabel("Giả thuyết của bạn")).toHaveValue(
      "Nghe lại câu khác",
    );
    await save(ui).click();
    await expect(ui.locator(".workSave")).toContainText("Đã lưu bản 3");
    await page.reload();
    await ui.getByText("Coach dự án", { exact: true }).click();
    await expect(coach.getByLabel("Giả thuyết của bạn")).toHaveValue(
      "Nghe lại câu khác",
    );
  });
});
