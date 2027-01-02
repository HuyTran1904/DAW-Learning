import { useEffect, useMemo, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { usePages } from "./ProductionBook";
import type { BookSession } from "./FoundationBook";
import { request } from "./http";
import type { PageRow, PieceTake } from "./models";
import { usePlayer } from "./audio";
import { monitor, type AudioPair } from "./productionAudio";
import { saveBlob } from "./song";
import { Numeric, Choice } from "./ProductionControls";
import {
  blank,
  emptyReceipt,
  practicePackage,
  sources,
  sound,
  layers,
  audioOnly,
  totalBars,
  seconds,
  controlPlan,
  resumeKey,
  place,
  viewed,
  type Source,
  type Receipt,
  type Assignment,
} from "./dawExchange";
import { DawLessons, sessions } from "./DawLessons";
import { DawJob } from "./DawJob";
import { DawMix, BlindMix } from "./DawMix";
import { DawReturn } from "./DawReturn";
import "./styles/daw-practice.css";

export type Listen = (
  a: AudioPair,
  title: string,
  options?: { repeat?: boolean; raw?: boolean; linked?: boolean },
) => void;
export type Perform = (job: () => Promise<() => void>) => void;
const guide = [
  "Chọn bốn ô có bass. Nghe đoạn sửa, xuất gói rồi giải nén vào thư mục mới.",
  "Trong project mới, đặt đúng tempo rồi chọn tiếng bass nghe rõ ở loa nhỏ.",
  "Nhập track Bass vào Piano roll trống. Tắt Realign events nếu cần giữ nghỉ đầu.",
  "Nghe vòng bốn ô. Kéo cạnh phải của một nốt bass ngắn đi một phần tư phách.",
  "Xuất lại từ đúng đầu vùng. Chọn WAV để kiểm tiếng hoặc MIDI để kiểm nốt.",
];
function defaults(src: Source, cursor: number): Assignment {
  const bpm = audioOnly(src.d) ? 96 : src.d.mix.piece.bpm;
  const n = totalBars(src.d, bpm);
  const first = Math.min(Math.max(1, cursor || 7), Math.max(1, n - 3)),
    last = Math.min(first === 1 && n > 1 ? n - 1 : n, first + 3);
  const before = first > 4 || (last === n && first > 1);
  return {
    ...blank,
    source: src.id,
    first,
    last,
    bpm,
    control: before ? Math.min(3, Math.max(1, first - 2)) : last + 1,
    controlEnd: before ? Math.min(4, first - 1) : Math.min(n, last + 2),
    layer: audioOnly(src.d) ? "Tất cả" : "Bass",
    goal: audioOnly(src.d)
      ? "Nghe mức đầu câu trên WAV rồi so với đoạn giữ nguyên."
      : "Rút một nốt bass để nghe rõ khoảng nghỉ.",
  };
}
export function DawPractice({ book, lane }: BookSession & { lane: string }) {
  const [params] = useSearchParams();
  const s = usePages(book, "daw-" + lane, emptyReceipt);
  const [library, set] = useState<Source[]>([]),
    [loaded, ready] = useState(false);
  const [busy, wait] = useState(false),
    [notice, say] = useState(""),
    [rights, allow] = useState(false);
  const [step, move] = useState(0),
    run = useRef(0);
  const p = usePlayer();
  const previous = useMemo(
    () => s.rows.map((r) => JSON.parse(r.payload) as Receipt),
    [s.rows],
  );
  const e = s.data,
    a = e.plan,
    src = library.find((x) => x.id === a.source);
  const home = "/learn/foundation/production?lane=" + lane;
  const stop = () => {
    run.current++;
    p.stop();
    wait(false);
  };
  const play: Listen = (audio, label, options = {}) => {
    p.playPcm(
      options.raw ? audio.channels : monitor(audio),
      audio.rate,
      label,
      !!options.repeat,
    );
    say(
      label + " · " + (audio.channels[0].length / audio.rate).toFixed(2) + " s",
    );
  };
  const perform: Perform = (job) => {
    stop();
    wait(true);
    say("");
    const version = run.current;
    job()
      .then((f) => {
        if (version === run.current) f();
      })
      .catch((x) => {
        if (version === run.current) say(x.message);
      })
      .finally(() => {
        if (version === run.current) wait(false);
      });
  };
  useEffect(() => {
    function key(ev: KeyboardEvent) {
      if (ev.key === "Escape") stop();
    }
    window.addEventListener("keydown", key);
    return () => {
      run.current++;
      window.removeEventListener("keydown", key);
    };
  }, []);
  useEffect(() => {
    let live = true;
    Promise.all([
      request<PageRow[]>("production/read", "POST", { ...book, lane }),
      request<PieceTake[]>("foundation/piece", "POST", book),
    ])
      .then(([rows, takes]) => {
        if (live) {
          set(sources(rows, takes));
          ready(true);
        }
      })
      .catch(() => say("Không đọc được sổ. Kiểm tra máy chủ."));
    return () => {
      live = false;
      run.current++;
    };
  }, [book, lane]);
  const initialized = useRef(false);
  useEffect(() => {
    if (!loaded || !s.loaded || initialized.current) return;
    initialized.current = true;
    const target = params.get("source"),
      id = params.get("id");
    const saved = previous.find((x) => x.id === id);
    if (saved) {
      open(saved);
      return;
    }
    const lesson = Number(params.get("lesson"));
    if (sessions[lesson - 1] && library.length) {
      open({
        ...emptyReceipt,
        plan: {
          ...defaults(src ?? library.at(-1)!, 7),
          lesson,
          goal: sessions[lesson - 1][1],
        },
      });
      return;
    }
    if (src && (!target || target === a.source)) return;
    const pick =
      library.find((x) => x.id === target) ??
      (!target ? library.at(-1) : undefined);
    if (pick)
      open({
        ...emptyReceipt,
        plan: defaults(pick, Number(params.get("bar"))),
      });
    else if (target) say("Không tìm thấy bản nguồn. Mở đúng sổ.");
  }, [loaded, s.loaded]);
  function open(x: Receipt) {
    stop();
    allow(false);
    move(0);
    say("");
    s.change({
      ...emptyReceipt,
      listen: undefined,
      control: undefined,
      offset: undefined,
      trackMap: undefined,
      matched: undefined,
      stemRegion: undefined,
      job: undefined,
      drill: undefined,
      stemSettings: undefined,
      amount: undefined,
      tempo: undefined,
      midi: undefined,
      wave: undefined,
      digest: undefined,
      delta: undefined,
      parent: undefined,
      decision: undefined,
      reason: undefined,
      ...x,
    });
  }
  function change(patch: Partial<Assignment>) {
    open({ ...emptyReceipt, plan: { ...a, ...patch } });
  }
  async function save(x: Receipt) {
    if (!(await s.save(x))) return false;
    try {
      localStorage.setItem(
        resumeKey(book),
        JSON.stringify({
          lane,
          id: x.id,
          lesson: x.plan.lesson,
          first: x.plan.first,
          place: place(x),
          kind: x.kind,
        }),
      );
    } catch {
      say("Đã lưu vào sổ. Không ghi được lối tắt.");
    }
    return true;
  }
  function preview(which: Assignment) {
    if (src)
      perform(async () => {
        const audio = await sound(src.d, which);
        return () => play(audio, "Ô " + which.first + "–" + which.last);
      });
  }
  useEffect(() => {
    if (s.loaded && loaded && src)
      try {
        localStorage.setItem(viewed(book, lane, a.lesson), "1");
      } catch {
        /* Optional reading history */
      }
  }, [s.loaded, loaded, src, book, lane, a.lesson]);
  const external = src && audioOnly(src.d),
    count = src ? totalBars(src.d, a.bpm) : 16;
  const numeric = (
    key: "first" | "last" | "control" | "controlEnd" | "bpm",
    label: string,
  ) => (
    <Numeric
      label={label}
      value={a[key]}
      min={key === "bpm" ? 40 : 1}
      max={key === "bpm" ? 240 : count}
      change={(n) => change({ [key]: n })}
    />
  );
  return (
    <>
      <section className="prod daw">
        <div className="fd-row">
          <h2>Thực hành trong FL Studio</h2>
          <button onClick={stop}>Dừng · Esc</button>
          <Link to={home} state={{ foundationBook: book }}>
            Quay lại bài
          </Link>
        </div>
        <output role="status">
          {p.deviceError ||
            s.error ||
            notice ||
            (busy ? "Đang kiểm tệp trên máy…" : "")}
        </output>
        {loaded && s.loaded && !library.length && (
          <p>
            Lưu bản đầu tại{" "}
            <Link to="/learn/foundation/piece" state={{ foundationBook: book }}>
              Bản 16 ô
            </Link>{" "}
            hoặc dùng WAV riêng ở Sản xuất.
          </p>
        )}
        <label>
          Chọn buổi
          <select
            disabled={s.busy || busy}
            value={a.lesson}
            onChange={(ev) => {
              const lesson = Number(ev.target.value);
              change({
                lesson,
                goal: sessions[lesson - 1][1],
                help: false,
                mode: undefined,
                prediction: "",
                layer: lesson === 1 && !external ? "Bass" : "Tất cả",
              });
            }}
          >
            {sessions.map(([name], i) => (
              <option key={name} value={i + 1}>
                {i + 1}. {name}
              </option>
            ))}
          </select>
        </label>
        <DawJob
          key={e.id}
          {...{
            book,
            lane,
            library,
            e,
            previous,
            save,
            open,
            play,
            perform,
            stop,
            busy: busy || s.busy || !s.loaded,
          }}
        />
        {s.loaded && loaded && (
          <BlindMix
            key={e.drill?.turn ?? "new"}
            deviceFailed={!!p.deviceError}
            slot={resumeKey(book) + lane}
            {...{
              e,
              previous,
              save,
              open,
              play,
              perform,
              stop,
              busy: busy || s.busy || !s.loaded,
            }}
          />
        )}
        {src && (
          <DawMix
            key={src.id + (e.stemSettings ? e.id : "")}
            {...{
              e,
              src,
              previous,
              save,
              open,
              play,
              perform,
              stop,
              busy: busy || s.busy,
            }}
          />
        )}
        {src && (
          <DawLessons
            key={[a.source, a.lesson, a.first, a.last, e.id].join(":")}
            {...{
              src,
              e,
              previous,
              save,
              open,
              play,
              perform,
              stop,
              change,
              busy: busy || s.busy,
            }}
          />
        )}
        <fieldset disabled={s.busy || busy}>
          {library.length > 0 && (
            <label>
              Bản nguồn
              <select
                value={a.source}
                onChange={(ev) => {
                  const x = library.find((x) => x.id === ev.target.value);
                  if (x) open({ ...emptyReceipt, plan: defaults(x, 7) });
                }}
              >
                <option value="">Chọn phiên bản</option>
                {library.map((x) => (
                  <option key={x.id} value={x.id}>
                    {x.label}
                  </option>
                ))}
              </select>
            </label>
          )}
          {src && (
            <>
              <div className="fd-row">
                {!external && (
                  <Choice
                    label="Lớp cần sửa"
                    value={a.layer}
                    list={layers}
                    change={(layer) => change({ layer })}
                  />
                )}
                {numeric("first", "Từ ô")}
                {numeric("last", "Đến ô")}
                {numeric("control", "Đối chứng từ")}
                {numeric("controlEnd", "Đối chứng đến")}
              </div>
              {external ? (
                <>
                  <p>
                    Chỉ có audio tổng. Không suy ra nốt hoặc stem. Nhập BPM và
                    tính ô từ đầu WAV.
                  </p>
                  {numeric("bpm", "Tempo tự khai")}
                </>
              ) : (
                <small>
                  SMF loại 1 · 480 PPQ · 4/4 · {a.bpm} BPM cố định · ô {a.first}{" "}
                  ở {seconds(a.first, a).toFixed(3)} s → ô 1 trong gói
                </small>
              )}
              <label>
                Mục tiêu nghe
                <input
                  value={a.goal}
                  maxLength={240}
                  onChange={(ev) => change({ goal: ev.target.value })}
                />
              </label>
              <div className="fd-row">
                <button onClick={() => preview(a)}>Nghe đoạn sửa</button>
                <button
                  onClick={() =>
                    preview(controlPlan({ ...a, layer: "Tất cả" }))
                  }
                >
                  Nghe đối chứng
                </button>
              </div>
              <small>
                Nốt qua biên bắt đầu lại hoặc dừng ở biên. Không có đuôi ngoài
                vùng, bản đồ đổi nhịp, tiếng plugin hoặc chuỗi hiệu ứng trong
                MIDI.
              </small>
              <label className="prod-box">
                <input
                  type="checkbox"
                  checked={rights}
                  onChange={(ev) => allow(ev.target.checked)}
                />
                Được phép mang WAV tham chiếu và đối chứng vào gói cá nhân
              </label>
              <button
                className="fd-primary"
                disabled={!rights}
                onClick={() =>
                  perform(async () => {
                    const { blob, entry } = await practicePackage(
                      src,
                      a,
                      crypto.randomUUID(),
                      book,
                      lane,
                    );
                    return () => {
                      void save(entry).then((ok) => {
                        if (ok) {
                          saveBlob(blob, "thuc-hanh.zip");
                          say("Đã kiểm và lưu lần xuất " + (s.rows.length + 1));
                        }
                      });
                    };
                  })
                }
              >
                Xuất gói thực hành
              </button>
            </>
          )}
        </fieldset>
        {e.id &&
          e.kind !== "web" &&
          previous.some((x) => x.id === (e.parent || e.id)) && (
            <DawReturn
              key={e.id}
              {...{
                e,
                previous,
                save,
                open,
                play,
                perform,
                stop,
                busy: busy || s.busy,
              }}
            />
          )}
      </section>
      <aside className="prod-dock daw">
        <h2>{book.project}</h2>
        <label>
          Lịch sử thực hành
          <select
            disabled={busy || s.busy}
            value={e.id}
            onChange={(ev) => {
              const x = previous.find((x) => x.id === ev.target.value);
              if (x) open(x);
            }}
          >
            <option value="">Nháp</option>
            {previous.map((x, i) => (
              <option key={x.id} value={x.id}>
                Lần {i + 1} ·{" "}
                {x.kind === "out"
                  ? "Xuất"
                  : x.kind === "web"
                    ? "Web"
                    : "Tệp về"}{" "}
                · {place(x)}
              </option>
            ))}
          </select>
        </label>
        <h3>Làm trong DAW · {a.lesson}</h3>
        <p>{sessions[a.lesson - 1][1]}</p>
        {a.lesson !== 1 && (
          <details
            open={
              !previous.some(
                (x) => x.plan.lesson === a.lesson && x.kind !== "out",
              ) && !e.job
            }
          >
            <summary>Gợi ý thao tác</summary>
            <p>{sessions[a.lesson - 1][2]}</p>
            <small>{sessions[a.lesson - 1][4]}</small>
          </details>
        )}
        <p>Tự thử · {sessions[a.lesson - 1][3]}</p>
        {a.lesson === 1 && (
          <>
            <h3>
              Bài đầu · {step + 1}/{guide.length}
            </h3>
            <p>
              {external
                ? "Đặt WAV vào Playlist tại đầu vùng. Thử thay mức một đoạn rồi xuất WAV từ cùng vị trí."
                : guide[step]}
            </p>
            {!external && (
              <div className="fd-row">
                <button disabled={!step} onClick={() => move(step - 1)}>
                  Bước trước
                </button>
                <button
                  disabled={step === guide.length - 1}
                  onClick={() => move(step + 1)}
                >
                  Bước tiếp
                </button>
              </div>
            )}
          </>
        )}
        <details>
          <summary>Tôi không nghe thấy gì</summary>
          <p>
            Thử WAV tham chiếu ở mức nhỏ. Nếu WAV có tiếng, kiểm nhạc cụ, mute
            và đường ra Master. MIDI chỉ mang sự kiện.
          </p>
        </details>
        <details>
          <summary>Nốt vào sai chỗ</summary>
          <p>
            Đặt ô trích đầu tiên tại ô 1, giữ BPM, kiểm khoảng nghỉ và vị trí
            Pattern trên Playlist.
          </p>
        </details>
        <Link to="/learn/foundation/piece" state={{ foundationBook: book }}>
          Về bản 16 ô
        </Link>
      </aside>
    </>
  );
}
