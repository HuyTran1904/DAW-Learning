import {expect,test} from "vitest";
import {scopeHint,studyHeader} from "./Teacher15";

test("preview lanes are ephemeral and separate from notebook identifiers",()=>{
  const a=studyHeader("inspect");
  expect(a["x-study15"]).toMatch(/^[a-f0-9]{32}$/);
  expect(a).toEqual(studyHeader("inspect"));
  expect(a["x-study15"]).not.toBe(studyHeader("chat")["x-study15"]);
});

test("offline checks stay within the evidence for the current comparison",()=>{
  expect(scopeHint("midi","midi_audio")).toContain("gõ theo phách");
  expect(scopeHint("gain","level_vocabulary")).toContain("cân RMS");
  expect(scopeHint("uncertain","level_vocabulary")).toContain("quá nhỏ");
  expect(scopeHint("uncertain")).not.toContain("giống nhau");
  expect(scopeHint("pair","untrusted")).not.toMatch(/untrusted|giống nhau/);
});
