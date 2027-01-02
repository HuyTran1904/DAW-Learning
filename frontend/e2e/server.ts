import { test as base } from "@playwright/test";
import { appendFileSync } from "node:fs";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { mkdtemp, rm } from "node:fs/promises";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { createInterface } from "node:readline";

export const test = base.extend<{
  simulateTeacher: boolean | "scope" | "usage" | "repeat";
  server: {
    url: string;
    libraryRoot: string;
    restart: () => Promise<void>;
    stop: () => Promise<void>;
  };
}>({
  simulateTeacher: [false, {option:true}],
  server: async ({simulateTeacher}, use) => {
    const root = await mkdtemp(join(tmpdir(), "daw-react-"));
    let port = "0";
    const start = async () => {
      const startTime=performance.now();
      const child = spawn(
        process.platform === "win32"
          ? ".venv/Scripts/python.exe"
          : ".venv/bin/python",
        ["-u", "-m", "api.e2e", root, port, ...(simulateTeacher===true?["--mock-teacher"]:simulateTeacher?["--mock-teacher",simulateTeacher]:[])],
        {
          cwd: process.env.DAW_TEST_ROOT || "..",
          // Keep the index across restarts of this test only. An inherited
          // DAW_KB can point at a learner's pinned or out-of-date catalog.
          env: { ...process.env, GEMINI_API_KEY: "", DAW_KB: join(root, "index") },
          stdio: ["pipe", "pipe", "inherit"],
        },
      );
      const lines = createInterface({ input: child.stdout });
      const [line] = await Promise.race([
        once(lines, "line"),
        once(child, "exit").then(() => {
          throw Error("startup");
        }),
      ]);
      const ready=JSON.parse(line);
      port=String(ready.port??ready);
      if(process.env.DAW_PC_TIMING)appendFileSync(process.env.DAW_PC_TIMING,
        JSON.stringify({backendMs:performance.now()-startTime,indexMs:ready.indexMs,appMs:ready.appMs})+"\n");
      return async () => {
        if (child.exitCode === null) {
          const done = once(child, "exit");
          child.stdin.end();
          const [exit,signal]=await done;
          if(exit!==0||signal)throw Error("server exit "+exit+" "+signal);
        }
      };
    };
    let stop = await start();
    try {
      await use({
        url: "http://127.0.0.1:" + port,
        libraryRoot: root,
        stop: () => stop(),
        restart: async () => {
          await stop();
          stop = await start();
        },
      });
    } finally {
      await stop();
      await rm(root, { recursive: true, force: true });
    }
  },
});
