import { VideoBrief } from "./VideoBrief";
import { ProductionFeedback } from "./ProductionFeedback";
import { ProjectPack } from "./ProjectPack";
import { sourceAudio } from "./productionMedia";
import { ProjectTrial } from "./SkillTrials";
import { SessionTools, recordPoint, type ReturnPoint } from "./SessionFocus";
import { useEffect, useState, useRef } from "react";
import { Link, useSearchParams, useLocation } from "react-router-dom";
import { type BookSession, SwitchBook } from "./FoundationBook";
import { usePages } from "./ProductionBook";
import { request } from "./http";
import type { PieceTake, StudioLesson, ListeningExample } from "./models";
import {
  bars,
  events,
  initMix,
  mixdown,
  monitor,
  tracks,
  type Mix,
  type AudioPair,
} from "./productionAudio";
import { readMedia, report, mediaFile, mediaKey } from "./productionMedia";
import { Controls, Numeric, Choice } from "./ProductionControls";
import { usePlayer } from "./audio";
import { inspectPcm } from "./pcm10";
import { saveBlob } from "./song";
import "./styles/production.css";

import {
  bounce,
  duration,
  markers,
  renderFile,
  type ProductionData,
} from "./productionDelivery";
import { Delivery, scenarios } from "./ProductionDeliveryPanel";
import {DawPractice} from "./DawPractice"
import {route as practiceRoute} from "./dawExchange"
export const lanes = ["pop", "rap", "house", "final"];
const initial: ProductionData = {
  mix: initMix(),
  source: 0,
  marks: [8, 9],
  unit: "Ô",
  text: {},
  step: 0,
  rate: 44100,
};
export function ProductionRoom(session: BookSession) {
  const [params] = useSearchParams(),
    requested = params.get("lane") ?? "pop";
  const lane = lanes.includes(requested) ? requested : "pop";
  if(params.get("practice")==="fl")return <DawPractice {...session} key={JSON.stringify([session.book,lane,params.toString()])} lane={lane}/>
  return (
    <ProductionStudio
      {...session}
      key={JSON.stringify([session.book, lane])}
      lane={lane}
    />
  );
}
function ProductionStudio({
  book,
  open,
  lane,
}: BookSession & { lane: string }) {
  const trial = useLocation().state ?? {};
  const resumePoint = useRef(
    useLocation().state?.returnPoint as ReturnPoint | undefined,
  );
  const [completed, listened] = useState("");
  const endings = useLocation().state?.circleDrafts as
    ListeningExample[] | undefined;
  const [, setParams] = useSearchParams();
  const s = usePages(book, lane, initial),
    d = s.data,
    m = d.mix,
    t = d.text;
  const [lessons, teach] = useState<StudioLesson[]>([]),
    [takes, list] = useState<PieceTake[]>([]);
  const [status, say] = useState(""),
    [solo, part] = useState("Tất cả"),
    [cue, seek] = useState(1);
  const [mark, select] = useState(0),
    [loop, repeat] = useState(false),
    [hidden, hide] = useState(false);
  const [revision, view] = useState(0),
    [waiting, wait] = useState(false);
  const undo = useRef<Mix[]>([]),
    run = useRef(0);
  const [ref, reference] = useState<AudioPair>();
  const p = usePlayer(() => {});
  const stage = d.step,
    lesson = lessons[stage];
  const pinned =
    stage === 9
      ? s.rows.find((row) => row.revision === Number(t.chosen))
      : undefined;
  const active: ProductionData = pinned ? JSON.parse(pinned.payload) : d;
  const times = markers(active);
  const linear = stage >= 1 && stage <= 4;
  const saved = revision ? s.rows[revision - 1] : s.rows.at(-1);
  const prior = saved
    ? (JSON.parse(saved.payload) as ProductionData)
    : undefined;
  const start = linear
    ? cue - 1
    : Math.floor((times[mark] * m.piece.bpm) / 240);
  useEffect(() => {
    if (!s.loaded || !lesson) return;
    const x = resumePoint.current;
    if (x?.lane === lane && JSON.stringify(book) === JSON.stringify(x.book)) {
      resumePoint.current = undefined;
      const saved = s.rows[x.revision - 1];
      if (!x.draft && !saved && x.revision) {
        say("Không tìm thấy bản đã lưu.");
        return;
      }
      load({
        ...((x.draft as ProductionData) ??
          (saved ? JSON.parse(saved.payload) : initial)),
        step: x.step,
      });
      seek(x.cursor + 1);
      select(x.mark ?? 0);
      hide(x.hint === "Tự làm");
      view(x.compare ?? 0);
      listened(x.heard);
      if (x.revision !== s.rows.length)
        say("Sổ đã có phiên bản khác. Lưu sẽ tạo bản mới.");
      return;
    }
    if (
      !recordPoint({
        book,
        kind: "production",
        lane,
        revision: s.rows.length,
        compare: revision,
        cursor: cue - 1,
        step: stage,
        mark,
        tab: lesson.title,
        hint: hidden ? "Tự làm" : "Mở hướng dẫn",
        heard: completed,
        draft: d,
      })
    )
      say("Không lưu được vị trí. Hãy lưu phiên bản.");
  }, [
    s.loaded,
    lesson,
    book,
    lane,
    s.rows,
    d,
    stage,
    cue,
    mark,
    hidden,
    completed,
    revision,
  ]);
  function stop() {
    run.current++;
    p.stop();
    wait(false);
  }
  useEffect(() => {
    let live = true;
    Promise.all([
      request<StudioLesson[]>("production/lessons"),
      request<PieceTake[]>("foundation/piece", "POST", book),
    ])
      .then(([x, y]) => {
        if (live) {
          teach(x);
          list(y);
        }
      })
      .catch(() => {
        if (live) say("Kiểm tra sổ và máy chủ rồi mở lại.");
      });
    return () => {
      live = false;
      run.current++;
    };
  }, [book]);
  function update(patch: Partial<Mix>, capture = false) {
    stop();
    listened("");
    undo.current = [...undo.current.slice(-19), m];
    s.change({
      check: undefined,
      mix: { ...m, ...patch },
      ...(d.feedback?.length ? { text: { ...t, recheck: "yes" } } : {}),
      ...(capture ? { capture: structuredClone(m) } : {}),
    });
  }
  function applyEndings() {
    if (!endings || d.external || cue > 15) return;
    function draft(example: ListeningExample) {
      const copy = structuredClone(m);
      for (let i = 0; i < 2; i++) {
        const slot = copy.piece.bars[cue - 1 + i];
        slot.harmony = 0;
        slot.interpretation = "";
        slot.clip = {
          layer: "voicing",
          notes: example.notes
            .filter((n) => Math.floor(n.tick / 1920) === i)
            .map((n) => ({ ...n, tick: n.tick % 1920 })),
        };
      }
      return copy;
    }
    stop();
    listened("");
    undo.current = [...undo.current.slice(-19), m];
    s.change({
      mix: draft(endings[1]),
      capture: draft(endings[0]),
      step: 3,
      check: undefined,
    });
    part("Tất cả");
    say(
      "Đã đặt hai kết A và B từ ô " +
        cue +
        ". Dùng 1 và 2 để so trên cùng câu.",
    );
  }
  function keep() {
    s.change({ capture: structuredClone(m) });
    say("Đã giữ A trong nháp.");
  }
  function field(key: string, title: string) {
    return (
      <label key={key}>
        {title}
        <input
          maxLength={320}
          disabled={s.busy || waiting}
          value={t[key] ?? ""}
          onChange={(e) => s.change({ text: { ...t, [key]: e.target.value } })}
        />
      </label>
    );
  }
  function playAudio(
    a: AudioPair,
    title: string,
    from = 0,
    seconds = 0,
    repeatClip = loop,
  ) {
    const first = Math.round(from * a.rate);
    if (first < 0 || first >= a.channels[0].length)
      throw Error("Mốc ngoài bản. Đặt lại mốc.");
    const clip = {
      rate: a.rate,
      channels: a.channels.map((c) =>
        c.slice(
          first,
          seconds ? first + Math.round(seconds * a.rate) : undefined,
        ),
      ),
    };
    const peak = Math.max(...clip.channels.map((x) => inspectPcm(x).peak));
    if (!peak)
      throw Error("Đoạn đang im. Kiểm tra ô nguồn hoặc chọn lớp có tiếng.");
    p.playPcm(monitor(clip), a.rate, title, repeatClip, () =>
      listened("Đã nghe " + title + " · mốc " + (mark + 1)),
    );
    say(
      title +
        " · " +
        (clip.channels[0].length / a.rate).toFixed(2) +
        " s · đỉnh mẫu trước bù nghe " +
        (20 * Math.log10(peak)).toFixed(1) +
        " dBFS",
    );
  }
  async function play(which: "A" | "B", whole = false) {
    stop();
    const token = run.current;
    const selected =
      which === "B" ? active : d.capture ? { ...d, mix: d.capture } : prior;
    if (!selected) {
      say("Giữ A hoặc chọn phiên bản đã lưu trước.");
      return;
    }
    const n = selected.mix;
    try {
      const from = markers(selected)[mark];
      if (!whole && !linear && from >= duration(selected))
        throw Error("Mốc ngoài bản. Đặt lại mốc.");
      if (
        selected.external ||
        selected.cut ||
        whole ||
        (pinned && which === "B")
      ) {
        wait(true);
        const a = await bounce(selected);
        if (run.current === token)
          playAudio(a, which, whole ? 0 : from, whole ? 0 : 6);
      } else {
        const at = linear ? cue - 1 : Math.floor((from * n.piece.bpm) / 240);
        const size = Math.min(
          linear ? (stage === 3 ? 16 : 8) : 4,
          (linear ? 16 : bars(n)) - at,
        );
        if (size < 1) throw Error("Không còn ô để nghe.");
        playAudio(
          mixdown(n, at, size, solo, linear),
          which,
          linear ? 0 : from - (at * 240) / n.piece.bpm,
        );
      }
    } catch (e) {
      say((e as Error).message);
    } finally {
      if (run.current === token) wait(false);
    }
  }
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if (e.key === "Escape") {
        stop();
        return;
      }
      if (
        e.repeat ||
        e.ctrlKey ||
        e.metaKey ||
        e.altKey ||
        (e.target as HTMLElement)?.closest("input,textarea,select")
      )
        return;
      if (e.key === "1" || e.key === "2") {
        e.preventDefault();
        void play(e.key === "1" ? "A" : "B");
      }
      if (
        e.code === "Space" &&
        !(e.target as HTMLElement)?.closest("button,a,summary")
      ) {
        e.preventDefault();
        if (p.playing) stop();
        else void play("B");
      }
    }
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  });
  function load(x: ProductionData) {
    stop();
    reference(undefined);
    listened("");
    undo.current = [];
    part("Tất cả");
    seek(1);
    s.change({
      ...x,
      external: x.external,
      reference: x.reference,
      cut: x.cut,
      projectId: d.projectId ?? x.projectId,
      feedback: d.feedback ?? x.feedback,
      capture: x.capture,
      bits: x.bits,
      check: x.check,
    });
  }
  async function importAudio(file: File, role: "source" | "reference") {
    stop();
    const token = run.current;
    wait(true);
    try {
      const read = await readMedia(file);
      if (token !== run.current) return;
      if (role === "source") {
        await mediaFile(mediaKey(read.proof), file);
        if (token !== run.current) return;
        load({
          ...initial,
          mix: initMix(),
          text: { ...t, origin: "", quietOK: "", recheck: "yes" },
          external: read.proof,
          reference: d.reference,
          bits: read.proof.subtype === "PCM_16" ? 16 : 24,
          rate: read.proof.rate === 48000 ? 48000 : 44100,
          unit: "Giây",
          marks: [0, Number((read.proof.seconds / 2).toFixed(2))],
        });
      } else {
        await mediaFile(mediaKey(read.proof), file);
        if (token !== run.current) return;
        reference(read.audio);
        s.change({
          reference: read.proof,
          text: { ...t, reference: report(read) },
        });
      }
      say(report(read));
    } catch (e) {
      say((e as Error).message);
    } finally {
      if (token === run.current) wait(false);
    }
  }
  async function exportWav() {
    stop();
    wait(true);
    try {
      const token = run.current;
      const file = await renderFile(active);
      if (!(await readMedia(file)).proof.peak)
        throw Error("Bản đang im. Thử kiểm tra đoạn nguồn.");
      if (token === run.current) saveBlob(file, "ban-nghe.wav");
    } catch (e) {
      say((e as Error).message);
    } finally {
      wait(false);
    }
  }
  function perform(task: () => Promise<() => void>) {
    stop();
    say("");
    wait(true);
    const token = run.current;
    void task()
      .then((done) => {
        if (run.current === token) done();
      })
      .catch((e) => {
        if (run.current === token) say((e as Error).message);
      })
      .finally(() => {
        if (run.current === token) wait(false);
      });
  }
  const scenario = scenarios[lanes.indexOf(lane)];
  const bar = events(m, Math.min(cue - 1, 15));
  if (!lesson || !s.loaded)
    return <p role="status">{s.error || status || "Đang mở sổ sản xuất…"}</p>;
  return (
    <>
      <section className="prod">
        <div className="fd-row prod-tabs">
          {lessons.map((x, j) => (
            <button
              key={x.title}
              disabled={s.busy}
              aria-pressed={j === stage}
              onClick={() => {
                stop();
                part("Tất cả");
                seek(1);
                hide(false);
                say("");
                s.change({ step: j });
              }}
            >
              {x.title}
            </button>
          ))}
        </div>
        <div className="fd-row prod-deck">
          <button disabled={!prior && !d.capture} onClick={() => play("A")}>
            1 · Nghe A
          </button>
          <button className="fd-primary" onClick={() => play("B")}>
            2 · Nghe B
          </button>
          <button onClick={stop}>Dừng</button>
          {!pinned && <button onClick={keep}>Giữ A</button>}
          <button
            aria-pressed={loop}
            onClick={() => {
              stop();
              repeat(!loop);
            }}
          >
            Lặp
          </button>
          <button
            disabled={!!pinned || !undo.current.length}
            onClick={() => {
              stop();
              s.change({ check: undefined, mix: undo.current.pop()! });
            }}
          >
            Hoàn tác
          </button>
          <small>
            {pinned ? "Bản giao " + pinned.revision + " · " : ""}
            {active.external ? "WAV" : active.mix.piece.bpm + " BPM"} ·{" "}
            {duration(active).toFixed(2)} s
          </small>
        </div>
        <p>{lesson.listen}</p>
        <div className="fd-row">
          {!pinned && !d.external && (
            <Choice
              label="Nghe lớp"
              list={["Tất cả", ...tracks, "Kick + bass"]}
              value={solo}
              change={(v) => {
                stop();
                part(v);
              }}
            />
          )}
          {linear && !d.external ? (
            <output>
              Nghe từ ô {start + 1} · {bar.length} sự kiện ở ô này
            </output>
          ) : (
            times.map((x, j) => (
              <button
                disabled={x >= duration(active)}
                key={j}
                aria-pressed={mark === j}
                onClick={() => {
                  stop();
                  select(j);
                }}
              >
                Mốc {j + 1} · {x.toFixed(2)} s
              </button>
            ))
          )}
          <button onClick={() => play("B", true)}>Nghe cả bản</button>
        </div>
        {times.some((x) => x >= duration(active)) && (
          <p role="alert">Mốc ngoài bản. Về Yêu cầu để đặt lại.</p>
        )}
        {p.deviceError && <p role="alert">{p.deviceError}</p>}
        <output aria-live="polite" role="status">
          {waiting ? "Đang đọc trên máy…" : status}
        </output>
        <fieldset disabled={waiting || s.busy}>
          {stage === 0 && (
            <VideoBrief
              {...{
                d,
                rows: s.rows,
                change: s.change,
                save: s.save,
                perform,
                play: playAudio,
                stop,
              }}
            />
          )}
          <ProjectTrial
            heard={completed}
            book={{ ...book, lane }}
            rows={s.rows}
            save={s.save}
            d={d}
            start={trial}
            load={load}
            change={s.change}
            play={(a, label) =>
              perform(async () => () => playAudio(a, label, 0, 0, false))
            }
          />
          {stage === 0 && (
            <>
              <div className="fd-row">
                <button onClick={() => load({ ...initial, mix: initMix() })}>
                  Nháp trống
                </button>
                <label>
                  Từ bản 16 ô
                  <select
                    value={d.source}
                    onChange={(e) => {
                      const r = takes[Number(e.target.value) - 1];
                      if (r)
                        load({
                          ...initial,
                          text: {
                            ...t,
                            origin: "",
                            quietOK: "",
                            recheck: "yes",
                          },
                          mix: initMix(structuredClone(r.data)),
                          source: r.revision,
                        });
                    }}
                  >
                    <option value={0}>Chọn bản gốc</option>
                    {takes.map((x) => (
                      <option key={x.revision} value={x.revision}>
                        Bản {x.revision} · {x.data.bpm} BPM
                      </option>
                    ))}
                  </select>
                </label>
                <label className="fd-wave-file">
                  Dùng WAV riêng
                  <input
                    type="file"
                    accept=".wav"
                    onChange={(e) => {
                      const f = e.target.files?.[0];
                      if (f) void importAudio(f, "source");
                      e.target.value = "";
                    }}
                  />
                </label>
                <label className="fd-wave-file">
                  Đo tham khảo
                  <input
                    type="file"
                    accept=".wav"
                    onChange={(e) => {
                      const f = e.target.files?.[0];
                      if (f) void importAudio(f, "reference");
                      e.target.value = "";
                    }}
                  />
                </label>
                {(ref || d.reference) && (
                  <button
                    onClick={() =>
                      perform(async () => {
                        const audio = ref ?? (await sourceAudio(d.reference!));
                        return () => playAudio(audio, "Tham khảo", 0, 8);
                      })
                    }
                  >
                    Nghe tham khảo
                  </button>
                )}
              </div>
              <small>
                Đổi nguồn thay nháp đang sửa. Lưu phiên bản trước. Nguồn WAV giữ
                riêng ở trình duyệt này.
              </small>
              {endings && !d.external && (
                <p>
                  Đặt hai kết thay nền trên bản sao ở ô nguồn và ô kế.{" "}
                  <button
                    disabled={
                      cue === 16 ||
                      !!m.piece.bars[cue - 1].clip ||
                      !!m.piece.bars[cue]?.clip
                    }
                    onClick={applyEndings}
                  >
                    Đặt kết A và B từ ô {cue}
                  </button>{" "}
                  Chọn hai ô chưa có clip.
                </p>
              )}
              {t.reference && <p>{t.reference}</p>}
              <div className="fd-answers">
                {field("goal", "Người nghe và mục tiêu")}
                {field("roles", "Vai trò các lớp")}
                {field("ask", "Cần hỏi lại")}
                {field("limit", "Thời lượng và số vòng sửa")}
              </div>
              <div className="fd-row">
                <Choice
                  label="Đơn vị mốc"
                  list={["Ô", "Giây"]}
                  value={d.unit}
                  change={(v) =>
                    s.change({
                      unit: v as "Ô" | "Giây",
                      marks: times.map((x) =>
                        v === "Ô" ? 1 + Math.floor((x * m.piece.bpm) / 240) : x,
                      ),
                    })
                  }
                />
                {d.marks.map((x, j) => (
                  <Numeric
                    key={j}
                    label={"Vị trí " + (j + 1)}
                    value={x}
                    min={d.unit === "Ô" ? 1 : 0}
                    max={300}
                    step={d.unit === "Ô" ? 1 : 0.01}
                    change={(n) =>
                      s.change({
                        marks: d.marks.map((y, i) => (i === j ? n : y)),
                      })
                    }
                  />
                ))}
              </div>
              {field("first", "Tiêu chí câu cuối")}
              {field("second", "Tiêu chí điểm vào")}
            </>
          )}
          {stage < 7 &&
            (d.external ? (
              <p>
                Chỉ có tín hiệu tổng. Không thể tách lớp hoặc xác định hợp âm.
                Dùng nháp 16 ô để thử riêng, rồi áp dụng trong DAW. Giữ WAV gốc
                để mở lại khi đổi máy.
              </p>
            ) : (
              <Controls
                stage={stage}
                m={m}
                update={update}
                cue={cue}
                seek={(v) => {
                  stop();
                  seek(v);
                }}
              />
            ))}
          {stage === 8 && s.rows.length > 0 && (
            <ProductionFeedback
              rows={s.rows}
              d={d}
              change={s.change}
              stop={stop}
              listen={(v, label, from, seconds, repeat = false) =>
                perform(async () => {
                  const audio = await bounce(v);
                  return () => playAudio(audio, label, from, seconds, repeat);
                })
              }
            />
          )}
          {(stage === 0 || stage >= 7) && (
            <Delivery
              {...{ d, scenario, update, field, stop, perform }}
              play={playAudio}
              rows={s.rows}
              change={s.change}
            />
          )}
          {stage === 5 && (
            <Link
              to="/learn/demo"
              state={{ workKey: { ...book, kind: "demo" } }}
            >
              Đối chiếu trong Demo 60–90 giây
            </Link>
          )}
          {stage === 6 && field("predict", "Dự đoán trước khi sửa")}
          {stage !== 9 && field("note" + stage, "Quyết định A/B và lý do")}
          {stage !== 9 &&
            field("side" + stage, "Điều thay đổi ở mốc đối chứng")}
        </fieldset>
      </section>
      <aside className="prod-dock">
        <h2>
          {lesson.title} · {book.project}
        </h2>
        <SwitchBook book={book} open={open} />
        <Link to={practiceRoute(lane)+(s.rows.length?"&source=mix-"+(revision||s.rows.length)+"&bar="+(linear?cue:Math.max(1,start+1)):"")} state={{foundationBook:book}}>Thực hành trong FL Studio</Link>
        <label>
          Dự án sản xuất
          <select
            value={lane}
            onChange={(e) => {
              stop();
              setParams({ lane: e.target.value });
            }}
          >
            {lanes.map((k, j) => (
              <option key={k} value={k}>
                {scenarios[j][0]}
              </option>
            ))}
          </select>
        </label>
        <p>{scenario[1]}</p>
        <Link
          to="/learn/foundation/piece"
          state={{
            foundationBook: book,
            ...(d.source
              ? { pieceResume: { revision: d.source, cursor: 0, stage: 4 } }
              : {}),
          }}
        >
          Về bản 16 ô {d.source || ""}
        </Link>
        <div className="fd-row">
          <button
            disabled={s.busy || waiting}
            onClick={async () => {
              if (
                await s.save({
                  ...d,
                  projectId: d.projectId ?? crypto.randomUUID(),
                })
              ) {
                say("Đã lưu bản " + (s.rows.length + 1));
                view(0);
              }
            }}
          >
            Lưu phiên bản
          </button>
          <button disabled={waiting} onClick={exportWav}>
            Xuất WAV
          </button>
        </div>
        {s.error && <p role="alert">{s.error}</p>}
        {field("version", "Tên bản · A, B hoặc C")}
        <small>
          Đã lưu {s.rows.length} bản ·{" "}
          {d.capture ? "A giữ trong nháp" : "A theo bản chọn"}
        </small>
        {s.rows.length > 0 && (
          <>
            <label>
              Phiên bản đối chiếu
              <select
                disabled={s.busy || waiting}
                value={revision || s.rows.length}
                onChange={(e) => {
                  stop();
                  view(+e.target.value);
                  s.change({ capture: undefined });
                }}
              >
                {s.rows.map((r) => (
                  <option key={r.revision} value={r.revision}>
                    Bản {r.revision} ·{" "}
                    {new Date(r.saved).toLocaleString("vi-VN")}
                  </option>
                ))}
              </select>
            </label>
            <button
              disabled={s.busy || waiting}
              onClick={() => prior && load(prior)}
            >
              Mở bản chọn để sửa tiếp
            </button>
          </>
        )}
        <ProjectPack
          book={{ ...book, lane }}
          d={d}
          rows={s.rows}
          play={(a) => perform(async () => () => playAudio(a, "Thử WAV", 0, 8))}
          replace={(f) => void importAudio(f, "source")}
        />
        {t.recheck === "yes" && (
          <small>
            Đã đổi nguồn hoặc mix. Đo và đối chiếu lại, nhận xét cũ vẫn thuộc
            bản gốc.
          </small>
        )}
        {t.importDraft === "yes" && (
          <small>Khôi phục từ nháp · chưa xác nhận giao.</small>
        )}
        <SessionTools
          book={book}
          skill={
            stage === 1
              ? "grid"
              : stage === 2
                ? "chord"
                : stage === 3
                  ? "scale"
                  : stage === 6
                    ? "ear"
                    : undefined
          }
        />
        <p>{lesson.independent}</p>
        <button aria-pressed={hidden} onClick={() => hide(!hidden)}>
          {hidden ? "Xem hướng dẫn" : "Tự làm"}
        </button>
        {!hidden && (
          <>
            <p>{lesson.experiment}</p>
            <p>{lesson.repair}</p>
            <details>
              <summary>Trong FL Studio</summary>
              <p>{lesson.daw}</p>
            </details>
          </>
        )}
        <Link
          to={"/learn/self/" + lesson.unit}
          state={{ book, resumeStudy: true }}
        >
          Bài gốc · {lesson.unit}
        </Link>
        <small>
          Ghi chú là tự khai. Chưa kiểm giọng thật, FLP hay nhận xét của khách.
        </small>
      </aside>
    </>
  );
}
