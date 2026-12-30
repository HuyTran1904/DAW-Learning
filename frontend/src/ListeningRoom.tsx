import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { answers, withFields, type Desk } from "./work16";
import { markers, pair, seconds } from "./evidence17";
import { channels, region, match, levelText, type Track } from "./region17";
import { useTracks, useAudition } from "./AudioSession";
import { BlindRound } from "./BlindRound";
import { claimPlayback } from "./playbackFocus";
import { SignalGate, hasSignal } from "./signalGate";

function useStats(track: Track | undefined, from: number, length: number) {
  return useMemo(
    () =>
      track && from >= 0
        ? region(channels(track.buffer), track.buffer.sampleRate, from, length)
        : undefined,
    [track, from, length],
  );
}
type Mode = "cue" | "main" | "control";
export function Waves({
  desk,
  comparison,
}: {
  desk: Desk;
  comparison?: boolean;
}) {
  const v = answers(desk.data),
    kind = desk.log!.key.kind;
  const c = comparison ?? (kind === "brief" && desk.data.stage === 4);
  return (
    <Room
      key={pair(v, c).join("")}
      desk={desk}
      c={c}
      coach={comparison !== undefined}
    />
  );
}
function Room({ desk, c, coach }: { desk: Desk; c: boolean; coach: boolean }) {
  const { data } = desk,
    v = answers(data),
    kind = desk.log!.key.kind;
  const slots = pair(v, c);
  const [mode, select] = useState<Mode>(() =>
    coach && markers(v, c, kind)[0].every((m) => seconds(m) >= 0)
      ? "main"
      : "cue",
  );
  const widthKey = c ? "lengthC" : "lengthAB";
  const width = Number(v[widthKey]) || 4;
  const [loop, repeat] = useState(false);
  const [active, show] = useState(-1);
  const clock = useRef(0),
    waveform = useRef<(HTMLCanvasElement | null)[]>([]);
  const timeline = useRef<HTMLInputElement>(null),
    elapsed = useRef<HTMLSpanElement>(null);
  function cursor(time: number) {
    clock.current = time;
    if (timeline.current) timeline.current.value = String(time);
    if (elapsed.current) elapsed.current.textContent = time.toFixed(2);
    waveform.current.forEach((el, i) => {
      if (!el) return;
      const t = tracks[i],
        ctx = el.getContext("2d");
      if (!t || !ctx) return;
      ctx.setTransform(2, 0, 0, 2, 0, 0);
      ctx.clearRect(0, 0, 560, 48);
      ctx.strokeStyle = i ? "#a78bfa" : "#38bdf8";
      ctx.lineWidth = 0.82;
      ctx.stroke(paths[i]!);
      const readout = el.nextElementSibling;
      if (readout)
        readout.textContent = good
          ? (starts[i] + time).toFixed(2) + " s"
          : "Kiểm mốc";
      if (!good) return;
      const px = 560 / t.proof.seconds;
      ctx.fillStyle = "#f59e0b33";
      ctx.fillRect(starts[i] * px, 0, span * px, 48);
      ctx.fillStyle = "#f3f5f8";
      ctx.fillRect((starts[i] + time) * px, 0, 1.5, 48);
    });
  }
  const [error, fail] = useState("");
  const [gain, trim] = useState([1, 1]);
  const [heard, log] = useState(0);
  const nodes = useRef<(HTMLAudioElement | null)[]>([]);
  const frame = useRef(0),
    generation = useRef(0);
  const looping = useRef(false);
  const gains = useRef(gain);
  const turning = useRef(-1);
  function stop() {
    ++generation.current;
    cancelAnimationFrame(frame.current);
    for (const a of nodes.current)
      if (a) {
        a.pause();
        a.volume = 0;
      }
    turning.current = -1;
    show(-1);
  }
  const audition = useAudition(desk, c);
  const files = useTracks(desk, slots, stop);
  const tracks = files.tracks;
  const points = markers(v, c, kind);
  if (!c)
    points.push([
      v.coachControl || "",
      v.coachOffset?.trim() || v.coachControl || "",
    ]);
  function windowAt(m: Mode) {
    const cue = seconds(v.cue?.trim() || "0:00");
    const starts =
      m === "cue" ? [cue, cue] : points[m === "main" ? 0 : 1].map(seconds);
    const span = Math.max(
      0,
      Math.min(
        width,
        ...tracks.map((t, i) => (t ? t.proof.seconds - starts[i] : width)),
      ),
    );
    return { starts, span };
  }
  const { starts, span } = windowAt(mode);
  const stats = [
    useStats(tracks[0], starts[0], span),
    useStats(tracks[1], starts[1], span),
  ];
  const balanced = match(stats[0]?.rms, stats[1]?.rms);
  const both = tracks.every(Boolean);
  const good = starts.every((t) => t >= 0) && span >= 0.25;
  const paths = useMemo(
    () => tracks.map((t) => t && new Path2D(t.shape)),
    [tracks[0], tracks[1]],
  );
  useLayoutEffect(() => cursor(clock.current));
  const label = c ? "mốc sửa" : "mốc chuyển";
  const tag = (i: number) => slots[i] + " · " + starts[i] + " giây";
  useLayoutEffect(() => {
    const players = nodes.current;
    function revisit() {
      stop();
      cursor(0);
      select("main");
    }
    const room = document.getElementById("compare17");
    room?.addEventListener("revisit", revisit);
    function silence() {
      ++generation.current;
      cancelAnimationFrame(frame.current);
      players.forEach((a) => a?.pause());
    }
    function visibility() {
      if (document.hidden) stop();
    }
    document.addEventListener("visibilitychange", visibility);
    window.addEventListener("pagehide", silence);
    return () => {
      room?.removeEventListener("revisit", revisit);
      document.removeEventListener("visibilitychange", visibility);
      window.removeEventListener("pagehide", silence);
      silence();
    };
  }, []);
  useEffect(() => {
    stop();
    cursor(0);
    log(0);
  }, [
    tracks[0]?.url,
    tracks[1]?.url,
    v.coachControl,
    v.coachOffset,
    v.cue,
    width,
    v.offsetB,
    v.offsetC,
    v.offsetControl,
    v.region,
    v.marker,
    v.changed,
    v.control,
  ]);
  function reset(levels = [1, 1]) {
    gains.current = levels;
    trim(levels);
    const i = turning.current,
      a = nodes.current[i];
    if (a) a.volume = 0.65 * levels[i];
  }
  function start(i: number, m: Mode = mode, at = 0) {
    const { starts, span } = windowAt(m);
    const a = nodes.current[i];
    stop();
    fail("");
    select(m);
    if (!a || desk.reading) return;
    if (starts.some((t) => t < 0)) {
      fail("Nhập phút và hai chữ số giây, ví dụ 0:24.");
      return;
    }
    if (span < 0.25) {
      fail(
        "Mốc nằm ngoài vùng nghe hoặc còn dưới 0,25 giây. Tua sớm hơn trên cả hai bản.",
      );
      return;
    }
    const token = generation.current;
    const begin = starts[i],
      end = begin + span;
    const first = at >= span ? 0 : Math.max(at, 0);
    let ramp = performance.now();
    let measured = false;
    const gate = new SignalGate(span);
    const buffer = tracks[i]!.buffer;
    const pcm = channels(buffer);
    let prev = begin + first;
    function blocked() {
      if (generation.current !== token) return;
      stop();
      fail(
        "Chưa phát được WAV. Kiểm tra loa Windows, quyền phát và định dạng PCM, rồi bấm nghe lại. Nháp vẫn còn.",
      );
    }
    function tick() {
      if (generation.current !== token || !a) return;
      if (a.currentTime >= end - 0.005 || a.ended) {
        if (!looping.current) {
          stop();
          cursor(0);
          return;
        }
        a.volume = 0;
        a.currentTime = begin;
        ramp = performance.now();
        if (a.paused) void a.play().catch(blocked);
      } else if (a.paused) {
        stop();
        return;
      }
      a.volume =
        0.65 *
        gains.current[i] *
        Math.max(
          0,
          Math.min(
            1,
            (performance.now() - ramp) / 32,
            (end - a.currentTime) / 0.045,
          ),
        );
      const t = a.currentTime;
      if (
        !measured &&
        gate.sample(
          t,
          !document.hidden &&
            !a.paused &&
            !a.seeking &&
            a.readyState >= 3 &&
            a.volume > 0 &&
            !a.muted,
          t > prev &&
            t - prev <= 0.12 &&
            hasSignal(pcm, buffer.sampleRate, prev, t),
        )
      ) {
        measured = true;
        log((mask) => mask | (1 << i));
        if (both && (m === "main" || (c && m === "control")))
          audition.record(i, m === "control");
      }
      prev = t;
      cursor(Math.max(0, a.currentTime - begin));
      frame.current = requestAnimationFrame(tick);
    }
    try {
      claimPlayback(a);
      a.volume = 0;
      a.currentTime = begin + first;
      turning.current = i;
      void a
        .play()
        .then(() => {
          if (generation.current !== token) return;
          show(i);
          ramp = performance.now();
          frame.current = requestAnimationFrame(tick);
        })
        .catch(blocked);
    } catch {
      blocked();
    }
  }
  function change(key: string, value: string) {
    stop();
    fail("");
    cursor(0);
    desk.change(withFields(data, { [key]: value }));
  }
  function pick(m: Mode) {
    select(m);
    cursor(0);
    stop();
    if (both) start(0, m);
    else fail("Chọn lại cả hai WAV để nghe cùng câu.");
  }
  function seek(time: number) {
    if (active >= 0) start(active, mode, time);
    else cursor(time);
  }
  useEffect(() => {
    function keys(e: KeyboardEvent) {
      if (
        e.ctrlKey ||
        e.metaKey ||
        e.altKey ||
        e.repeat ||
        document.querySelector("dialog[open]") ||
        !(e.target instanceof Element) ||
        !e.target.closest(".work16") ||
        e.target.closest("input,select,textarea")
      )
        return;
      if (e.key === " " && e.target.closest("button,summary,a")) return;
      if (e.key === "Escape") stop();
      else if (!both) return;
      else if (e.key === "1" || e.key === "2")
        start(Number(e.key) - 1, mode, clock.current);
      else if (e.key.toLowerCase() === "l") {
        looping.current = !loop;
        repeat(!loop);
      } else if (e.key === " ") {
        if (active < 0) start(0, mode, clock.current);
        else stop();
      } else return;
      e.preventDefault();
    }
    window.addEventListener("keydown", keys);
    return () => window.removeEventListener("keydown", keys);
  });
  return (
    <section className="room17" id="compare17" tabIndex={-1}>
      <div className="workBar">
        <h3>Nghe đối chiếu · {slots.join(" / ")}</h3>
        <small>Trên PC · chỉ lưu số đo và ghi chú</small>
      </div>
      <p>
        {c
          ? "Giữ mức nghe nhỏ. So độ dài đuôi sau chữ cuối rồi kiểm tra chiều sâu ở câu khác."
          : kind === "demo"
            ? "Theo nhịp qua điểm chuyển. Khi bớt đệm, điệp khúc có mở ra hay câu trước bị hụt?"
            : "So cùng một câu, nghe riêng phụ âm cuối trước khi quyết định giữ lớp đệm."}
      </p>
      {c && !["Giữ A", "Giữ B"].includes(v.take) && (
        <p>
          Chưa chọn hướng cụ thể. Dùng A nghe thử, quay về Chọn hướng trước khi
          ghi kết luận.
        </p>
      )}
      <div className="workFields">
        {slots.map((slot, i) => {
          const w = data.waves.find((f) => f.slot === slot),
            t = tracks[i];
          return (
            <div key={slot} className="source17">
              <label className="pick17">
                WAV {slot}
                <span aria-hidden="true">
                  {t ? "Đổi tệp · phát được" : "Chọn tệp"}
                </span>
                <input
                  aria-label={"WAV " + slot}
                  accept=".wav"
                  type="file"
                  disabled={desk.busy || desk.deliveryBusy}
                  onChange={(e) => {
                    const f = e.target.files?.[0];
                    e.target.value = "";
                    if (f) void files.measure(slot, f);
                  }}
                />
              </label>
              {files.loading === slot && (
                <small role="status">Đang đo cục bộ…</small>
              )}
              {w && (
                <small>
                  {w.seconds.toFixed(2)} giây · {w.rate / 1000} kHz · đỉnh mẫu{" "}
                  {levelText(w.peak)}{" "}
                  {w.peak === 0
                    ? " · Không có tín hiệu. Kiểm tra tuyến Master rồi xuất và nghe lại."
                    : w.peak >= 0.99
                      ? " · Đỉnh cao. Hạ mức nghe, xem Master trong FL Studio và so lại. Chưa thể kết luận méo."
                      : ""}
                </small>
              )}
              {t ? (
                <>
                  <audio
                    hidden
                    ref={(el) => {
                      nodes.current[i] = el;
                    }}
                    src={t.url}
                    preload="auto"
                  />
                  <button disabled={desk.reading} onClick={() => start(i)}>
                    Nghe {slot} từ mốc
                  </button>
                </>
              ) : w ? (
                <p>Chỉ còn số đo. Chọn lại WAV để nghe.</p>
              ) : (
                <p>Chưa có tín hiệu để vẽ dạng sóng.</p>
              )}
            </div>
          );
        })}
      </div>
      {files.error && <p role="alert">{files.error}</p>}
      <div className="workBar">
        <label>
          Mốc phát chung (m:ss)
          <input
            value={v.cue ?? ""}
            maxLength={6}
            placeholder="0:00"
            onChange={(e) => {
              select("cue");
              change("cue", e.target.value);
            }}
          />
        </label>
        <label>
          Độ dài vùng (giây)
          <input
            type="number"
            min={1}
            max={20}
            value={width}
            onChange={(e) => {
              change(
                widthKey,
                String(
                  Math.min(20, Math.max(1, Math.floor(Number(e.target.value)))),
                ),
              );
            }}
          />
        </label>
        <button
          disabled={!both}
          aria-pressed={mode === "main"}
          onClick={() => pick("main")}
        >
          Nghe {label} {points[0][0]}
        </button>
        {(c || v.coachControl) && (
          <button
            disabled={!both}
            aria-pressed={mode === "control"}
            onClick={() => pick("control")}
          >
            Nghe đối chứng {c ? v.control : v.coachControl}
          </button>
        )}
      </div>
      <details>
        <summary>Căn cùng câu nhạc khi bố cục khác</summary>
        <p>
          Ghi mốc theo bản {slots[0]} trong bài. Nếu bản {slots[1]} vào câu sớm
          hoặc muộn hơn, nhập thời gian riêng dưới đây rồi bấm nghe {label}.
        </p>
        <div className="workFields">
          {(c
            ? ["offsetC", "offsetControl"]
            : v.coachControl
              ? ["offsetB", "coachOffset"]
              : ["offsetB"]
          ).map((k, i) => (
            <label key={k}>
              Mốc riêng {slots[1]} · {i ? "đối chứng" : label} (m:ss)
              <input
                value={v[k] ?? ""}
                maxLength={6}
                placeholder={points[i][0]}
                onChange={(e) => change(k, e.target.value)}
              />
            </label>
          ))}
        </div>
      </details>
      {tracks.map(
        (t, i) =>
          t && (
            <div key={slots[i]} className="wave17" data-active={active === i}>
              <strong>{slots[i]}</strong>
              <canvas
                width={1120}
                height={96}
                role="img"
                aria-label={"Dạng sóng " + slots[i]}
                ref={(el) => {
                  waveform.current[i] = el;
                }}
              />
              <small />
            </div>
          ),
      )}
      {both && good && (
        <label>
          Tua trong vùng · <span ref={elapsed}>0.00</span> / {span.toFixed(2)}{" "}
          giây
          <input
            type="range"
            ref={timeline}
            defaultValue="0"
            min={0}
            max={span}
            step={0.05}
            onChange={(e) => seek(Number(e.target.value))}
          />
        </label>
      )}
      <div className="workBar">
        <button onClick={stop}>Dừng nghe WAV</button>
        {both && (
          <>
            <label>
              <input
                type="checkbox"
                checked={loop}
                onChange={(e) => {
                  looping.current = e.target.checked;
                  repeat(e.target.checked);
                }}
              />{" "}
              Lặp vùng
            </label>
            {slots.map((s, i) => (
              <button
                key={s}
                className={active === i ? "action10" : ""}
                onClick={() => start(i, mode, clock.current)}
              >
                Chuyển sang {s}
              </button>
            ))}
            {good && (
              <BlindRound
                desk={desk}
                labels={slots}
                play={(i) => start(i)}
                stop={stop}
                heard={heard}
                clear={() => {
                  log(0);
                  fail("");
                }}
                context={
                  tag(0) + " / " + tag(1) + " · " + span.toFixed(2) + " giây"
                }
                error={
                  error ||
                  (!balanced || gain.some((g) => !g)
                    ? "Chưa đủ tín hiệu. Đóng lượt, kiểm tra mức nghe và chọn đoạn có âm ở cả hai bản."
                    : "")
                }
              />
            )}
          </>
        )}
      </div>
      {error && <p role="alert">{error}</p>}
      {both && (
        <details>
          <summary>Mức nghe và số đo vùng chọn</summary>
          <p>
            Đo trên mẫu gốc, toàn bộ kênh trong cùng khoảng dài{" "}
            {span.toFixed(2)} giây. RMS ước lượng năng lượng, không phải LUFS.
            Đỉnh mẫu khác true peak. Không đánh giá độ rõ lời hoặc chất lượng
            phối.
          </p>
          <div className="workFields">
            {stats.map((s, i) => (
              <label key={i}>
                Mức {slots[i]} · {(100 * gain[i]).toFixed(1)}%
                <input
                  type="range"
                  min="0"
                  max="1"
                  step=".001"
                  value={gain[i]}
                  title={(100 * gain[i]).toFixed(1) + "%"}
                  onDoubleClick={() =>
                    reset(gain.map((g, j) => (i === j ? 1 : g)))
                  }
                  onPointerDown={(e) => {
                    const input = e.currentTarget,
                      y = e.clientY,
                      x = e.clientX,
                      g0 = gain[i];
                    input.setPointerCapture(e.pointerId);
                    input.onpointermove = (event) => {
                      if (
                        Math.abs(event.clientY - y) >
                        Math.abs(event.clientX - x) + 4
                      ) {
                        event.preventDefault();
                        reset(
                          gains.current.map((g, j) =>
                            i === j
                              ? Math.min(
                                  1,
                                  Math.max(0, g0 + (y - event.clientY) / 160),
                                )
                              : g,
                          ),
                        );
                      }
                    };
                    input.onlostpointercapture = () => {
                      input.onpointermove = null;
                    };
                  }}
                  onChange={(e) =>
                    reset(
                      gain.map((g, j) =>
                        j === i ? Number(e.target.value) : g,
                      ),
                    )
                  }
                />
                {s ? (
                  <small>
                    {tag(i)} · RMS {levelText(s.rms)} · đỉnh mẫu{" "}
                    {levelText(s.peak)}
                  </small>
                ) : (
                  "Chưa đo được vùng."
                )}
              </label>
            ))}
          </div>
          <button
            disabled={!balanced}
            onClick={() =>
              balanced &&
              reset(
                gain.map((g, i) =>
                  Math.min(
                    g,
                    balanced[i] *
                      Math.min(gain[0] / balanced[0], gain[1] / balanced[1]),
                  ),
                ),
              )
            }
          >
            Cân thử theo RMS
          </button>
          <button onClick={() => reset()}>Đặt lại mức nghe</button>
          {!balanced && (
            <p>
              Vùng im lặng, gần im lặng hoặc quá ngắn. Kiểm tra vùng xuất trong
              Playlist, chọn ít nhất 0,25 giây có tín hiệu rồi nghe lại.
            </p>
          )}
          <p>
            Chỉ giảm bên lớn hơn. So lại bằng tai trên cùng câu ở mức nhỏ. Giữ
            nguyên WAV gốc.
          </p>
        </details>
      )}
    </section>
  );
}
