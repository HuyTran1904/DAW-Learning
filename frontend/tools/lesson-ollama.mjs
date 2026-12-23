// Run against a local preview with Ollama installed. No model downloads.
import { chromium } from "playwright";
import assert from "node:assert/strict";
import { join } from "node:path";

const port = Number(process.argv[2]);
const folder = process.argv[3];
assert(
  Number.isInteger(port) && port > 0 && port <= 65535 && folder,
  "Provide the preview port and screenshot directory",
);
const base = "http://127.0.0.1:" + port;
const browser = await chromium.launch({ channel: "msedge", headless: true, args: ["--disable-gpu"] });
try {
  const page = await browser.newPage({
    viewport: { width: 1366, height: 768 },
  });
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  page.on("response", (r) => {
    if (r.status() >= 400) errors.push(String(r.status()));
  });
  await page.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (url.protocol.startsWith("http") && url.origin !== base) {
      errors.push("Unexpected external request");
      return route.abort();
    }
    return route.continue();
  });
  await page.goto(base + "/studio/analyze");
  const coach = page.locator(".mixCoach");
  const input = coach.getByLabel("Câu hỏi cho Coach");
  const answer = coach.locator("article");
  await coach.getByLabel("Dùng Ollama trên máy").check();
  for (const [index, question] of [
    "So sánh Harmless và Harmor",
    "Tại sao lại như vậy?",
    "Giải thích đơn giản hơn",
    "Hợp âm đảo là gì?",
  ].entries()) {
    if (index === 1 || index === 2)
      await answer.getByText(question, { exact: true }).click();
    else await input.fill(question);
    const reply = page.waitForResponse(
      (r) => r.url().includes("/api/v1/mix-coach?"),
      { timeout: 90000 },
    );
    await coach.getByRole("button", { name: "Hỏi Coach", exact: true }).click();
    const data = await (await reply).json();
    assert.equal(data.model_id, "qwen2.5:0.5b");
    await answer.getByText(data.summary, { exact: true }).waitFor();
    const cards = answer.locator(".coachComparison > div");
    if (index < 3) {
      assert.equal(await cards.count(), 2);
      assert.deepEqual(data.sources.map((s) => s.title).sort(), [
        "Harmless",
        "Harmor",
      ]);
      for (const [i, s] of data.sources.entries()) {
        assert.equal(
          await cards.nth(i).locator("a").getAttribute("href"),
          s.url,
        );
        for (const claim of data.claims.filter(
          (c) => c.evidence.length === 1 && c.evidence[0] === s.id,
        )) {
          assert(
            (await cards.nth(i).innerText()).includes(
              claim.text.replace(s.title + " · ", ""),
            ),
          );
        }
      }
      const tops = await cards.evaluateAll((items) =>
        items.map((card) =>
          [...card.querySelectorAll("small")].map(
            (el) => el.getBoundingClientRect().top,
          ),
        ),
      );
      assert.deepEqual(tops[0], tops[1]);
      if (index === 1) assert.match(data.explanation, /IMG/);
      if (index === 2) assert.doesNotMatch(data.explanation, /IMG/);
    } else {
      assert.equal(await cards.count(), 0);
      assert.equal(data.topic, "ref-mt-invertedtriads");
    }
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await answer.screenshot({
      path: join(folder, "teacher-" + index + ".png"),
    });
    console.log(
      question,
      data.model_id,
      data.sources.map((s) => s.section),
    );
  }
  assert.deepEqual(errors, []);
} finally {
  await browser.close();
}
