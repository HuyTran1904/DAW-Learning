// @vitest-environment jsdom
import { test, expect } from "vitest";
import { MemoryRouter } from "react-router-dom";
import { act, render as mount, screen } from "@testing-library/react";
import { App } from "./App";
import { prototype } from "./prototype";
import { render } from "./audio";
import { move } from "./score";
test("first action", async () => {
  const ready=prototype.load();
  const store={...prototype,load:()=>ready};
  mount(
    <MemoryRouter>
      <App store={store} label="Thử" />
    </MemoryRouter>,
  );
  expect(screen.getByText("Đang mở phòng học…")).toBeTruthy();
  await act(async()=>{await ready});
  expect(screen.getByRole("link",{name:/Bắt đầu học/}).getAttribute("href")).toBe(
    "/practice/clap",
  );
});
test("100 BPM one bar with isolated late clap", async () => {
  const { target, draft } = await prototype.load();
  const a = render(target, 48000),
    b = render(draft.score, 48000);
  expect(a.length).toBe(115200);
  expect(a[86400]).not.toBe(0);
  expect(b[86400]).toBe(0);
  expect(b[93600]).not.toBe(0);
  expect(move(draft.score, 3, 7200)).toEqual(target);
});
