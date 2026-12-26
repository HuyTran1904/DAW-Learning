import {coachHeaders,ReviewTeaching,useProvider} from "./CloudCoach";
import { useEffect, useRef, useState } from "react";
import type {
  ReviewResult,
  StrikeReading,
  Guidance,
  Criterion,
} from "./models";
import { SectionMap, SectionEditor } from "./SectionMap";
import { MetricCard } from "./ReviewBook";
import type { Entry } from "./submissionMetrics";
import { CoachPlayer } from "./CoachPlayer";

const kinds = {
  reference: "So hai MIDI",
  melody: "Giọng đơn và MIDI",
  groove: "Nhịp MIDI",
  voicing: "Bè MIDI",
  lowend: "Kick và bass",
  vocal: "Lead và backing",
  arrangement: "Verse và hook",
};
type Kind = keyof typeof kinds;

export function StudioReview({
  genre,
  initialKind = "groove",
  history,
  add,
  stop,
}: {
  genre: string;
  initialKind?: Kind;
  history: Entry[];
  add: (row: Entry) => void;
  stop?: () => void;
}) {
  const provider=useProvider();
  const upload = useRef<HTMLInputElement>(null);
  const [decision, decide]=useState("");
  const [full, setFull] = useState(false);
  const [recording, track] = useState<File>();
  const [open, toggle] = useState(false);
  const [kind, pick] = useState<Kind>(initialKind);
  const [result, show] = useState<ReviewResult>();
  const [status, say] = useState("");
  const [busy, wait] = useState(false);
  const [measuredGenre, measured] = useState("");
  const [tip, setTip] = useState<{
    genre: string;
    source: ReviewResult;
    message: string;
    criteria: Criterion[];
  }>();
  useEffect(() => {
    if (!result || genre === measuredGenre) return;
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      try {
        const res = await fetch("/api/v1/review-guidance", {
          method: "POST",
          headers: { "x-classroom": "1", "content-type": "application/json" },
          signal: controller.signal,
          body: JSON.stringify({ genre, kind }),
        });
        if (!res.ok) throw Error();
        const { listen: message, criteria }: Guidance = await res.json();
        if (typeof message !== "string" || !Array.isArray(criteria))
          throw Error();
        if (!controller.signal.aborted)
          setTip({ genre, source: result, message, criteria });
      } catch {
        if (!controller.signal.aborted)
          setTip({
            genre,
            source: result,
            criteria: [],
            message: "Chưa cập nhật được gợi ý nghe. Số đo vẫn giữ nguyên.",
          });
      }
    }, 180);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [result, genre, kind, measuredGenre]);
  const pending = useRef<AbortController | null>(null);
  const synth = useRef<AudioContext | null>(null);
  const mapping = full && kind === "arrangement";
  const refPair = kind === "reference" || kind === "melody";
  const pair = kind === "lowend" || kind === "vocal" || refPair;
  const midi = kind === "reference" || kind === "groove" || kind === "voicing";
  function clear() {
    pending.current?.abort();
    pending.current = null;
    window.dispatchEvent(new Event("stopcoach"));
    wait(false);
    show(undefined);
    decide("");
    track(undefined);
    setTip(undefined);
    say("");
  }
  useEffect(() => {
    function halt() {
      const ctx = synth.current;
      synth.current = null;
      if (ctx) void ctx.close();
    }
    window.addEventListener("stopcoach", halt);
    return () => {
      window.removeEventListener("stopcoach", halt);
      pending.current?.abort();
      halt();
    };
  }, []);
  function hear(hit: StrikeReading) {
    stop?.();
    window.dispatchEvent(new Event("stopcoach"));
    const ctx = new AudioContext();
    synth.current = ctx;
    const offset = hit.delta / 1000;
    const t = ctx.currentTime + 0.08 + Math.max(0, -offset);
    for (const [start, hz] of [
      [t, 1046],
      [t + offset, 330],
    ]) {
      const osc = ctx.createOscillator(),
        gain = ctx.createGain();
      osc.frequency.value = hz;
      osc.connect(gain);
      gain.connect(ctx.destination);
      gain.gain.setValueAtTime(0.09, start);
      gain.gain.exponentialRampToValueAtTime(0.0001, start + 0.16);
      osc.start(start);
      osc.stop(start + 0.16);
    }
    window.setTimeout(
      () => {
        if (synth.current === ctx) {
          synth.current = null;
          void ctx.close();
        }
      },
      (Math.abs(offset) + 0.5) * 1000,
    );
  }
  async function submit(form: HTMLFormElement) {
    clear();
    const data = new FormData(form);
    const a = data.get("a") as File,
      b = data.get("b") as File | null;
    const opts: Record<string, string | number | boolean> = {
      kind,
      genre,
      aligned: data.has("aligned"),
    };
    if (kind === "voicing") opts.key = String(data.get("key") || "");
    for (const name of [
      "lane",
      "division",
      "delay",
      "origin",
      "hook",
      "length",
      "swing",
    ])
      if (data.has(name)) opts[name] = Number(data.get(name));
    const times = data.getAll("second").map(Number);
    if (mapping && times.some((v, i) => i > 0 && v - times[i - 1] < 0.499999)) {
      say("Sắp xếp mốc tăng dần, cách nhau ít nhất 0,5 giây.");
      return;
    }
    const settings = mapping
      ? {
          ...opts,
          markers: data
            .getAll("marker")
            .map((name, i) => ({ name, start: times[i] })),
        }
      : opts;
    const controller = new AbortController();
    pending.current = controller;
    wait(true);
    say("Đang kiểm tra trên máy…");
    const timer = setTimeout(() => controller.abort(), 60000);
    try {
      const response = await fetch("/api/v1/studio-review?size=" + a.size, {
        method: "POST",
        signal: controller.signal,
        headers: {
          "x-classroom": "1",
          ...coachHeaders(provider),
          "x-review": encodeURIComponent(JSON.stringify(settings)),
        },
        body: new Blob(b ? [a, b] : [a]),
      });
      if (response.status === 422 && (await response.json()).code === "mixed_meter") {
        if (!controller.signal.aborted)
          say("MIDI có số chỉ nhịp thay đổi hoặc mâu thuẫn. Chia tệp theo vùng cùng số chỉ nhịp và đặt nhịp ở đầu mỗi đoạn. Chưa ghi kết quả.");
        return;
      }
      if (!response.ok) throw Error();
      const r: ReviewResult = await response.json();
      if (!controller.signal.aborted) {
        if (mapping) track(a);
        measured(genre);
        show(r);
        say("");
      }
    } catch {
      if (pending.current === controller)
        say(
          controller.signal.aborted
            ? "Quá thời gian. Thử đoạn ngắn hơn."
            : mapping
              ? "Kiểm tra WAV tối đa 5 phút, 96 MiB. Mốc cuối phải cách đuôi tệp ít nhất 0,5 giây."
              : refPair
                ? "Kiểm tra hai tệp cùng mốc, mẫu MIDI và số kênh."
                : midi
                  ? "Kiểm tra lane và MIDI loại 0 hoặc 1, tối đa 512 KiB."
                  : "Kiểm tra thời lượng, mốc và hai vùng. Stem cần cùng độ dài, số kênh và tần số lấy mẫu.",
        );
    } finally {
      clearTimeout(timer);
      if (pending.current === controller) wait(false);
    }
  }
  const currentTip =
    tip?.genre === genre && tip.source === result ? tip : undefined;
  const criteria =
    genre === measuredGenre ? result?.criteria : currentTip?.criteria;
  return (
    <details
      onToggle={(e) => {
        if (e.target !== e.currentTarget) return;
        toggle(e.currentTarget.open);
        if (!e.currentTarget.open) clear();
      }}
    >
      <summary>Nộp bài · MIDI, stem và bố cục</summary>
      {open && (
        <>
          <div className="tools">
            {(Object.keys(kinds) as Kind[]).map((k) => (
              <button
                key={k}
                aria-pressed={kind === k}
                onClick={() => {
                  clear();
                  setFull(false);
                  pick(k);
                }}
              >
                {kinds[k]}
              </button>
            ))}
          </div>
          <form
            className="reviewForm"
            key={kind}
            onChange={(e) => {
              clear();
              if (
                e.target instanceof HTMLInputElement &&
                e.target.type === "file"
              ) {
                const check =
                  e.currentTarget.querySelector<HTMLInputElement>(
                    "[name=aligned]",
                  );
                if (check) check.checked = false;
              }
            }}
            onSubmit={(e) => {
              e.preventDefault();
              void submit(e.currentTarget);
            }}
          >
            <p>
              {kind === "melody"
                ? "Giọng khô, không có nhạc đệm, WAV một kênh tối đa 30 giây. MIDI một bè cùng mốc."
                : kind === "reference"
                  ? "Đưa bài chơi và mẫu đích MIDI cùng mốc, cùng số nốt của lane."
                  : midi
                    ? "Dùng MIDI nhiều ô nhịp từ File → Export → MIDI file. Giữ tempo và nhịp trong tệp."
                    : pair
                      ? "Xuất từng bè từ cùng vùng Playlist, giữ cả khoảng trống đầu."
                      : mapping
                        ? "Chọn WAV tối đa 5 phút, 96 MiB. Dùng các mốc từ Playlist."
                        : "Chọn hai vùng không chồng nhau trong cùng tệp WAV."}
            </p>
            {kind === "arrangement" && (
              <label>
                <input
                  type="checkbox"
                  checked={full}
                  onChange={(e) => setFull(e.target.checked)}
                />
                Đo toàn bài theo mốc
              </label>
            )}
            {mapping && <SectionEditor reset={clear} />}
            <div className="tools">
              <label>
                {midi
                  ? "Bài MIDI"
                  : kind === "melody"
                    ? "Giọng đơn WAV"
                    : pair
                      ? kind === "vocal"
                        ? "Stem lead"
                        : "Stem kick"
                      : "Bản phối WAV"}
                <input
                  ref={upload}
                  name="a"
                  type="file"
                  required
                  accept={midi ? ".mid,.midi" : ".wav"}
                />
              </label>
              {pair && (
                <>
                  <label>
                    {refPair
                      ? "Mẫu MIDI đích"
                      : kind === "vocal"
                        ? "Stem backing"
                        : "Stem bass"}
                    <input
                      name="b"
                      type="file"
                      required
                      accept={refPair ? ".mid,.midi" : ".wav"}
                    />
                  </label>
                  <label>
                    <input type="checkbox" name="aligned" required />
                    {refPair
                      ? "Hai tệp cùng mốc xuất"
                      : "Hai stem cùng mốc xuất"}
                  </label>
                </>
              )}
              {kind === "voicing" && (
                <label>
                  Giọng của bài
                  <select name="key" defaultValue="">
                    <option value="">Chưa xác định</option>
                    {["major", "minor"].map((mode) => (
                      <optgroup
                        label={mode === "major" ? "Trưởng" : "Thứ"}
                        key={mode}
                      >
                        {"C C# D D# E F F# G G# A A# B"
                          .split(" ")
                          .map((note) => (
                            <option key={note} value={note + " " + mode}>
                              {note} {mode === "major" ? "trưởng" : "thứ"}
                            </option>
                          ))}
                      </optgroup>
                    ))}
                  </select>
                </label>
              )}
              {kind === "reference" && (
                <label>
                  Lane MIDI
                  <input
                    type="number"
                    name="lane"
                    min={0}
                    max={127}
                    required
                    defaultValue={36}
                  />
                </label>
              )}
              {kind === "groove" && (
                <>
                  <label>
                    Lane MIDI
                    <input
                      type="number"
                      name="lane"
                      min={0}
                      max={127}
                      required
                      defaultValue={36}
                    />
                  </label>
                  <label>
                    Chia mỗi phách
                    <select name="division" defaultValue="2">
                      <option>1</option>
                      <option>2</option>
                      <option>4</option>
                    </select>
                  </label>
                  <label>
                    Swing theo cặp
                    <select name="swing">
                      <option value="0">Thẳng</option>
                      <option value=".6">60%</option>
                      <option value=".667">Gần 2/3</option>
                    </select>
                  </label>
                  <label>
                    Độ trễ đích (ms)
                    <input
                      name="delay"
                      type="number"
                      min={-250}
                      max={250}
                      defaultValue={0}
                      required
                    />
                  </label>
                </>
              )}
              {!mapping && !refPair && kind !== "voicing" && (
                <label>
                  {midi ? "Phách đầu" : pair ? "Từ giây" : "Đầu verse (s)"}
                  <input
                    name="origin"
                    type="number"
                    min={0}
                    max={900}
                    step=".001"
                    defaultValue={0}
                    required
                  />
                </label>
              )}
              {!mapping && kind === "arrangement" && (
                <label>
                  Đầu hook (s)
                  <input
                    name="hook"
                    type="number"
                    min={0}
                    step=".001"
                    defaultValue={4}
                    required
                  />
                </label>
              )}
              {!mapping && !refPair && !midi && (
                <label>
                  Độ dài vùng (s)
                  <input
                    name="length"
                    type="number"
                    min=".5"
                    max={30}
                    step=".001"
                    defaultValue={4}
                    required
                  />
                </label>
              )}
              {provider?.provider==="gemini"&&<small>Gửi số đo đã kiểm tới {provider.model} · dự phòng {provider.estimate} USD</small>}
              {busy ? (
                <button type="button" onClick={clear}>
                  Hủy kiểm tra
                </button>
              ) : (
                <button className="cta" type="submit">
                  Kiểm tra bài
                </button>
              )}
            </div>
          </form>
          <span aria-live="polite">{status}</span>
          {result && (
            <article>
              <small>Kết quả đo · {kinds[kind]}</small>
              <h3>{result.evidence}</h3>
              <p>{result.limitation}</p>
              <ReviewTeaching report={result}/>
              <ReviewDecision kind={kind} result={result}/>
              {!!result.hits?.length && <TimingPriority hits={result.hits} hear={hear}/>}
              {recording &&
                !!result.sections?.length &&
                !!result.curve?.length && (
                  <SectionMap
                    file={recording}
                    rate={result.section_rate ?? 0}
                    sections={result.sections}
                    curve={result.curve}
                    stop={stop}
                  />
                )}
              {!!result.hits?.length && (
                <>
                  <p>
                    Âm cao là lưới đích, âm trầm là nốt đã chơi. Đây là âm minh
                    họa thời điểm.
                  </p>
                  <TimingRoll notes={result.hits} play={hear} />
                  <div className="coachRows">
                    {result.hits.map((r, i) => (
                      <button key={i} onClick={() => hear(r)}>
                        ▶ Ô {r.bar} · phách {r.beat} · {r.time.toFixed(3)} s ·{" "}
                        {r.delta.toFixed(2)} ms · lực {r.velocity} · dài{" "}
                        {r.duration.toFixed(3)} s
                      </button>
                    ))}
                  </div>
                </>
              )}
              {!!result.chords?.length && (
                <div className="coachRows" tabIndex={0}>
                  {result.chords.map((s, i) => (
                    <p key={i}>{s}</p>
                  ))}
                </div>
              )}
              {!!result.clips?.length && (
                <CoachPlayer
                  clips={result.clips}
                  range={result.window ?? []}
                  say={say}
                  stop={stop}
                />
              )}
              {!!result.findings?.length && (
                <details className="readingSet">
                  <summary>Đọc số đo · {result.findings.length}</summary>
                  {result.findings.map((f,index) => (
                    <section className="reviewPath" key={f.title}>
                      <strong>{kind.toUpperCase()}-{index+1} · {f.title}</strong>
                      <span>{f.evidence}</span>
                      <small>{f.limit}</small>
                      <span>Nghe thử · {f.check}</span>
                    </section>
                  ))}
                </details>
              )}
              {result.metric && (
                <MetricCard
                  metric={result.metric}
                  history={history}
                  add={add}
                />
              )}
              <fieldset>
                <legend>Sau khi thử trên bản sao trong FL Studio</legend>
                <p>Nghe A là bản đầu và B là bản sửa cùng đoạn, cùng mức. Chọn tạm cho lượt này.</p>
                <div className="tools">
                  {["Giữ A","Giữ B","Chưa rõ"].map(option=>
                    <button type="button" key={option} aria-pressed={decision===option}
                      onClick={()=>decide(option)}>{option} · lần nghe này</button>)}
                </div>
                <p role="status">{decision==="Chưa rõ"?"Đảo thứ tự nghe. Nếu vẫn khó phân biệt, giữ bản đầu.":
                  decision?decision+" · Đổi một yếu tố rồi đo lại cùng thiết lập.":"Ghi lần đo trước khi thay tệp nếu muốn so lại."}</p>
                <button type="button" onClick={()=>{
                  window.dispatchEvent(new Event("stopcoach"));
                  upload.current?.focus();
                  upload.current?.scrollIntoView({block:"center"});
                }}>Chọn bản sửa để đo lại</button>
              </fieldset>
              <b aria-live="polite">
                {measuredGenre === genre
                  ? result.listen
                  : currentTip
                    ? currentTip.message
                    : "Đang cập nhật gợi ý nghe…"}
              </b>
              {criteria?.map((c) => (
                <StyleStudy key={genre + c.family} c={c} />
              ))}
            </article>
          )}
        </>
      )}
    </details>
  );
}

function StyleStudy({ c }: { c: Criterion }) {
  const [choice, select] = useState("");
  return (
    <section className="reviewPath styleStudy">
      <small>Nghe theo phong cách · {c.family}</small>
      <strong>{c.title}</strong>
      <span>{c.experiment}</span>
      <span>{c.listen_for}</span>
      <small>{c.requires}</small>
      <div className="tools" role="group" aria-label={"Tự nghe · " + c.family}>
        {["Bản gốc", "Bản thử", "Chưa rõ"].map((option) => (
          <button
            type="button"
            key={option}
            aria-pressed={choice === option}
            onClick={() => select(option === choice ? "" : option)}
          >
            {option}
          </button>
        ))}
      </div>
      <span aria-live="polite">
        {choice === "Chưa rõ"
          ? "Rút ngắn đoạn nghe còn một ô nhịp. Cân mức và chỉ đổi một yếu tố."
          : choice
            ? choice +
              " · Đảo thứ tự phát, nghe lại ở cùng mức âm. Ghi mốc bạn vẫn nghe ra khác biệt."
            : ""}
      </span>
    </section>
  );
}

function TimingRoll({
  notes,
  play,
}: {
  notes: StrikeReading[];
  play: (n: StrikeReading) => void;
}) {
  const [page, setPage] = useState(0);
  const pageCount = Math.ceil(notes.length / 24);
  const current = Math.min(page, pageCount - 1);
  const hits = notes.slice(current * 24, current * 24 + 24);
  const start = Math.min(...hits.flatMap((n) => [n.time, n.goal]));
  const end = Math.max(
    ...hits.map((n) => Math.max(n.time + n.duration, n.goal + 0.04)),
  );
  return (
    <div className="timingRoll">
      <div className="tools">
        <b>Piano Roll · MIDI {hits[0].lane}</b>
        {pageCount > 1 && (
          <>
            <button disabled={!current} onClick={() => setPage(current - 1)}>
              Lùi 24 nốt
            </button>
            <span>
              {current + 1}/{pageCount}
            </span>
            <button
              disabled={current === pageCount - 1}
              onClick={() => setPage(current + 1)}
            >
              Tiếp 24 nốt
            </button>
          </>
        )}
      </div>
      <small>
        Vạch tím là đích. Chọn thanh xanh để nghe chênh lệch với lưới.
      </small>
      <div className="timingLane">
        {hits.map((n, i) => (
          <div className="timingLine" key={i}>
            <i
              style={{ left: (100 * (n.goal - start)) / (end - start) + "%" }}
            />
            <button
              aria-label={
                "Nghe nốt " +
                (current * 24 + i + 1) +
                " tại " +
                n.time.toFixed(3) +
                " giây"
              }
              style={{
                left: (100 * (n.time - start)) / (end - start) + "%",
                width: (100 * n.duration) / (end - start) + "%",
                opacity: 0.55 + (0.45 * n.velocity) / 127,
              }}
              onClick={() => play(n)}
              title={n.delta.toFixed(2) + " ms"}
            />
          </div>
        ))}
      </div>
    </div>
  );
}

function ReviewDecision({kind,result}:{kind:Kind;result:ReviewResult}){
  const m=result.metric;
  const complete=m && m.total>0 && m.used===m.total && !m.extra;
  const [first,last]=result.window??[];
  const region=last>first && kind!=="arrangement" ? first.toFixed(2)+"–"+last.toFixed(2)+" s" : "";
  const method={
    groove:"Trung vị độ lệch tuyệt đối theo lưới MIDI",
    reference:"Ghép từng nốt cùng lane trong ±120 ms",
    voicing:"Trung vị khoảng cách bè ngoài ở mốc nhiều nốt",
    melody:"Trung vị sai lệch tuyệt đối của nốt đủ ổn định",
    arrangement:result.sections?.length?"RMS từng nửa giây":"Hiệu mức RMS hook và verse",
    vocal:"So tỷ lệ năng lượng theo dải trong cửa sổ 250 ms",
    lowend:"So phần năng lượng dải trầm đến 250 Hz trong cửa sổ 250 ms",
  }[kind];
  return <div className="labTry">
    <small>{kind.toUpperCase()} · studio-1 · {m||result.sections?.length?"Đo được":"Thiếu dữ liệu cho chỉ số tổng hợp"} · {method} {region}</small>
    {complete && kind==="reference" && <p>Đã ghép đủ {m.total} nốt đích, không dư nốt trong lane. Kiểm lại sắc thái khi nghe.</p>}
    {complete && kind==="groove" && m.value===0 && <p>Trung vị khớp lưới đã chọn. Vẫn cần nghe những nốt riêng lẻ.</p>}
    <p><b>Thử ngay · </b>{result.action}</p>
    <small>Cần nghe kiểm chứng · Giữ bản đầu, thử trên bản sao trong FL Studio rồi chuyển lại cùng mốc để quyết định.</small>
  </div>;
}

function TimingPriority({hits,hear}:{hits:StrikeReading[];hear:(hit:StrikeReading)=>void}){
  const hit=hits.reduce((a,b)=>Math.abs(a.delta)>=Math.abs(b.delta)?a:b);
  const offset=Number(hit.delta.toFixed(2));
  return <section className="labTry">
    <strong>Nghe trước · Ô {hit.bar}, phách {Number(hit.beat.toFixed(2))} · {hit.time.toFixed(3)} s</strong>
    <p>{offset===0?"Trùng mốc trong độ chính xác hiển thị.":
      "Trong các nốt đã ghép, nốt lệch nhiều nhất vào "+(offset>0?"muộn ":"sớm ")+Math.abs(offset)+" ms."}
      {" "}Đây là thời điểm MIDI. Độ trễ có thể là chủ ý.</p>
    <button type="button" onClick={()=>hear(hit)}>Nghe minh họa nốt và mốc đích</button>
    <p>Trong Piano roll, thử dịch riêng nốt này về mốc trên bản sao. Giữ nguyên lực nhấn, nghe cùng click rồi hoàn tác để so.</p>
  </section>;
}
