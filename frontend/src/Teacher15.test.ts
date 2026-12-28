import {expect,test} from "vitest";
import {studyHeader} from "./Teacher15";

test("preview lanes are ephemeral and separate from notebook identifiers",()=>{
  const a=studyHeader("inspect");
  expect(a["x-study15"]).toMatch(/^[a-f0-9]{32}$/);
  expect(a).toEqual(studyHeader("inspect"));
  expect(a["x-study15"]).not.toBe(studyHeader("chat")["x-study15"]);
});
