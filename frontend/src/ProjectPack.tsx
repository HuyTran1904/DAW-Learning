import { useEffect, useState, useRef } from "react";
import { Link } from "react-router-dom";
import { request } from "./http";
import type { PageKey, PageRow } from "./models";
import {
  discardBatch,
  cacheMedia,
  mediaKey,
  readMedia,
} from "./productionMedia";
import type { ProductionData } from "./productionDelivery";
import type { AudioPair } from "./productionAudio";
import {
  inventory,
  locate,
  packStudy,
  snapshots,
  unpackStudy,
  type Asset,
} from "./studyPack";
import { saveBlob } from "./song";

export function ProjectPack({
  d,
  rows,
  book,
  play,
  replace,
}: {
  d: ProductionData;
  rows: PageRow[];
  book: PageKey;
  play: (a: AudioPair) => void;
  replace: (file: File) => void;
}) {
  const [assets, list] = useState<Asset[]>(),
    [selected, pick] = useState<string[]>([]);
  const [preview, stage] = useState<Awaited<ReturnType<typeof unpackStudy>>>(),
    [destination, set] = useState<PageKey>();
  const [message, say] = useState(""),
    [busy, wait] = useState(false),
    [committing, commit] = useState(false);
  const [candidate, offer] = useState<File>();
  const task = useRef<AbortController | undefined>(undefined);
  useEffect(() => () => task.current?.abort(), []);
  useEffect(() => {
    list(undefined);
    pick([]);
  }, [d, rows]);
  async function run(work: (signal: AbortSignal) => Promise<void>) {
    const c = new AbortController();
    task.current = c;
    wait(true);
    say("Đang đọc trên máy…");
    try {
      await work(c.signal);
      c.signal.throwIfAborted();
    } catch (e) {
      stage(undefined);
      say(
        c.signal.aborted
          ? "Đã hủy, chưa tạo sổ."
          : e instanceof TypeError || e instanceof SyntaxError
            ? "Sai cấu trúc gói."
            : (e as Error).message,
      );
    } finally {
      wait(false);
      commit(false);
    }
  }
  const snap = snapshots(rows, d);
  function scan(signal: AbortSignal) {
    return locate(inventory(snap.pages, snap.draft), signal, say).then((a) => {
      signal.throwIfAborted();
      list(a);
      pick([]);
      say(
        "Tìm thấy " +
          a.filter((x) => x.file).length +
          " / " +
          a.length +
          " nguồn.",
      );
    });
  }
  return (
    <details className="study-pack">
      <summary>Mang dự án kèm âm thanh</summary>
      <small>
        Chỉ để tự học. Gồm sổ sản xuất và ghi chú riêng. Giao khách ở Tốt
        nghiệp.
      </small>
      <fieldset disabled={busy}>
        <button onClick={() => run(scan)}>Kiểm kê dự án</button>
        {assets && (
          <>
            <p>
              {book.project} · {rows.length} bản {snap.draft ? " + nháp" : ""} ·
              giao {d.text.chosen || "chưa chọn"}
            </p>
            <small>
              {d.capture ? "Giữ A và B" : "A theo phiên bản"} ·{" "}
              {d.marks.join(" → ")} ({d.unit}). Chỉ chọn WAV được phép sao chép.
            </small>
            {assets.map((a) => (
              <label key={a.key}>
                <input
                  type="checkbox"
                  disabled={!a.file}
                  checked={selected.includes(a.key)}
                  onChange={(e) =>
                    pick(
                      e.target.checked
                        ? [...selected, a.key]
                        : selected.filter((x) => x !== a.key),
                    )
                  }
                />
                {a.roles.join(", ")} ·{" "}
                {a.file
                  ? (a.file.size / 1048576).toFixed(2) + " MiB"
                  : "Thiếu · nối lại"}
              </label>
            ))}
            <button
              onClick={() =>
                run(async (signal) => {
                  const blob = await packStudy(
                    { ...snap, project: book.project, lane: book.lane },
                    assets,
                    selected,
                    signal,
                    say,
                  );
                  signal.throwIfAborted();
                  saveBlob(blob, "hoc-tap.dawlearn");
                  say("Đã tạo gói học tập.");
                })
              }
            >
              Xuất gói học · bỏ {assets.length - selected.length} nguồn
            </button>
            <label>
              Nối WAV theo nội dung
              <input
                type="file"
                multiple
                accept=".wav"
                onChange={(e) => {
                  const files = Array.from(e.target.files ?? []);
                  e.target.value = "";
                  if (files.length)
                    void run(async (signal) => {
                      offer(undefined);
                      const found = new Map<string, File>();
                      for (const f of files) {
                        signal.throwIfAborted();
                        const read = await readMedia(f),
                          key = mediaKey(read.proof);
                        if (!assets.some((a) => a.key === key)) {
                          offer(f);
                          throw Error(
                            "Khác dữ liệu. Chưa đổi nguồn. Nghe thử trước khi dùng làm WAV mới.",
                          );
                        }
                        found.set(key, f);
                      }
                      await cacheMedia(found, signal);
                      await scan(signal);
                    });
                }}
              />
            </label>
            {candidate && (
              <>
                <button
                  onClick={() =>
                    run(async (signal) => {
                      const a = await readMedia(candidate);
                      signal.throwIfAborted();
                      play(a.audio);
                      say("Chỉ nghe thử · chưa liên kết");
                    })
                  }
                >
                  Nghe tệp khác
                </button>
                <button
                  onClick={() => {
                    replace(candidate);
                    offer(undefined);
                  }}
                >
                  Thay nguồn nháp và đo lại
                </button>
              </>
            )}
          </>
        )}
        <label>
          Nhập bản sao học tập
          <input
            type="file"
            accept=".dawlearn"
            onChange={(e) => {
              const f = e.target.files?.[0];
              e.target.value = "";
              if (f)
                void run(async (signal) => {
                  stage(undefined);
                  set(undefined);
                  const p = await unpackStudy(f, signal, say);
                  signal.throwIfAborted();
                  stage(p);
                  say("Đã kiểm gói. Chưa ghi.");
                });
            }}
          />
        </label>
        {preview && (
          <>
            <p>
              {preview.m.project} · {preview.m.pages.length} bản{" "}
              {preview.m.draft ? "(cuối là nháp)" : ""} · thiếu{" "}
              {preview.m.assets.length - preview.files.size} WAV
            </p>
            <button
              onClick={() =>
                run(async (signal) => {
                  const { m, files } = preview;
                  signal.throwIfAborted();
                  const pages = m.pages.slice();
                  if (m.draft) {
                    const last = JSON.parse(pages.at(-1)!);
                    last.text.importDraft = "yes";
                    pages[pages.length - 1] = JSON.stringify(last);
                  }
                  const payload = {
                    profile: book.profile,
                    project: m.project,
                    lane: m.lane,
                    pages,
                    saved: m.saved,
                  };
                  await request<boolean>(
                    "production/validate",
                    "POST",
                    payload,
                  ).catch(() => {
                    throw Error(
                      "Dữ liệu sổ không hợp lệ hoặc không kết nối được máy chủ.",
                    );
                  });
                  const stamp = Date.now();
                  const batch = new Map(
                    [...files].map(([k, f]) => [
                      k,
                      new File([f], "nguon.wav", {
                        type: f.type,
                        lastModified: stamp,
                      }),
                    ]),
                  );
                  const added = await cacheMedia(batch, signal);
                  if (signal.aborted) {
                    await discardBatch(added, stamp);
                    signal.throwIfAborted();
                  }
                  commit(true);
                  const response = await fetch("/api/v1/production/import", {
                    method: "PUT",
                    headers: {
                      "content-type": "application/json",
                      "x-classroom": "1",
                    },
                    body: JSON.stringify(payload),
                  });
                  if (!response.ok) {
                    await discardBatch(added, stamp);
                    throw Error(
                      "Không nhập được sổ. Kiểm dữ liệu và dung lượng máy.",
                    );
                  }
                  const result: PageKey = await response.json();
                  set(result);
                  stage(undefined);
                  say("Đã lưu bản sao riêng.");
                })
              }
            >
              Tạo sổ riêng
            </button>
            <button
              onClick={() => {
                stage(undefined);
                say("Đã hủy, chưa tạo sổ.");
              }}
            >
              Hủy nhập
            </button>
          </>
        )}
      </fieldset>
      {busy && !committing && (
        <button onClick={() => task.current?.abort()}>Hủy tác vụ</button>
      )}
      <output role="status">{message}</output>
      {destination && (
        <Link
          to={"/learn/foundation/production?lane=" + destination.lane}
          state={{
            foundationBook: {
              profile: destination.profile,
              project: destination.project,
            },
          }}
        >
          Mở bản sao · {destination.project}
        </Link>
      )}
    </details>
  );
}
