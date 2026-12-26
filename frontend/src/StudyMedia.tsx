import { useEffect, useRef, useState } from "react";
import type { StudyLog, DeepLesson, WaveProof } from "./models";
import { scales } from "./studyLabels";
import { ListeningTools } from "./ListeningTools";
import { LevelMeasurements } from "./LevelMeasurements";
import { SpectrumMeasurements } from "./SpectrumMeasurements";
export function differentLengths(files: WaveProof[]) {
  const seconds = files.map((f) => f.seconds);
  return (
    seconds.length > 1 && Math.max(...seconds) - Math.min(...seconds) > 0.05
  );
}

export function WaveFormat({
  proof: f,
  edges = false,
}: {
  proof: WaveProof;
  edges?: boolean;
}) {
  if (!f.channels || !f.subtype)
    return <small> · Chưa lưu định dạng. Chọn lại WAV để kiểm.</small>;
  return (
    <small>
      {" "}
      · {f.channels === 1 ? "Mono" : "Stereo"} · {f.subtype}
      {edges && f.leading_zero != null && f.trailing_zero != null && (
        <span className="wave-edges91">
          Khung mẫu bằng 0 sau giải mã trên mọi kênh · Đầu {f.leading_zero} (
          {(f.leading_zero / f.rate).toFixed(4)} s) · Cuối {f.trailing_zero} (
          {(f.trailing_zero / f.rate).toFixed(4)} s). Nhiễu rất nhỏ cũng có thể
          kết thúc khoảng này. Tự nghe điểm vào và đuôi.
        </span>
      )}
    </small>
  );
}
type Slot = WaveProof["slot"];
export function Waves({
  revision,
  edges,
  measure,
  e,
  patch,
  slots,
  wait,
}: {
  e: StudyLog;
  patch: (p: Partial<StudyLog>) => void;
  revision: boolean;
  edges: boolean;
  measure?: DeepLesson["measure"];
  slots: Slot[];
  wait: (v: boolean) => void;
}) {
  const [files, choose] = useState<Partial<Record<Slot, File>>>({});
  const [urls, set] = useState<Partial<Record<Slot, string>>>({});
  const [names, nameFiles] = useState<Partial<Record<Slot, string>>>({});
  const refs = useRef<HTMLAudioElement[]>([]);
  const [warning, warn] = useState("");
  const [loading, setLoading] = useState(false);
  const live = useRef(new Set<string>());
  useEffect(() => {
    const all = live.current;
    return () => {
      all.forEach((url) => URL.revokeObjectURL(url));
      all.clear();
    };
  }, []);
  async function load(file: File, k: Slot) {
    setLoading(true);
    wait(true);
    try {
      const r = await fetch("/api/v1/self/wave?slot=" + k, {
        method: "POST",
        headers: { "x-classroom": "1" },
        body: file,
        signal: AbortSignal.timeout(30000),
      });
      if (!r.ok) throw Error();
      const f: WaveProof = await r.json();
      if (e.files.some((x) => x.slot !== k && x.digest === f.digest))
        throw Error();
      const old = urls[k];
      if (old) {
        refs.current[slots.indexOf(k)]?.pause();
        URL.revokeObjectURL(old);
        live.current.delete(old);
      }
      const url = URL.createObjectURL(file);
      live.current.add(url);
      const next = { ...urls, [k]: url };
      const previous = e.files.find((x) => x.slot === k);
      const replacing =
        !!previous &&
        (previous.digest !== f.digest ||
          previous.rate !== f.rate ||
          previous.seconds !== f.seconds ||
          (previous.channels != null && previous.channels !== f.channels));
      const resetRevision =
        revision &&
        replacing &&
        k !== "C" &&
        e.files.some((x) => x.slot === "C");
      if (resetRevision && next.C) {
        refs.current[2]?.pause();
        live.current.delete(next.C);
        URL.revokeObjectURL(next.C);
        delete next.C;
      }
      set(next);
      nameFiles((oldNames) => ({
        ...oldNames,
        [k]: file.name,
        ...(resetRevision ? { C: undefined } : {}),
      }));
      if (measure === "spectrum" || measure === "levels") {
        const selected = { ...files, [k]: file };
        if (resetRevision) delete selected.C;
        choose(selected);
      }
      if (previous && !replacing) {
        // Refresh missing legacy metadata without erasing the learner's ratings.
        patch({ files: e.files.map((x) => (x.slot === k ? f : x)) });
      } else {
        patch({
          files: [
            ...e.files.filter(
              (x) => x.slot !== k && (!resetRevision || x.slot !== "C"),
            ),
            f,
          ],
          choice: "",
          ...(replacing
            ? { ratings: scales.map(() => -1), timing: "", confidence: "" }
            : {}),
          independent: false,
        });
      }
      warn(
        replacing
          ? "Đã đổi bản " +
              k +
              ". Kiểm lại mốc, nhận xét và mức tự chấm." +
              (resetRevision ? " Hãy nộp cặp mới trước khi chọn lại C." : "")
          : "",
      );
    } catch {
      warn(
        "Không nhận được WAV " +
          k +
          ". Kiểm tệp trùng, định dạng, dung lượng hoặc kết nối. Số đo đang hiện là bản trước.",
      );
    } finally {
      setLoading(false);
      wait(false);
    }
  }
  return (
    <>
      {slots.map((k, i) => {
        const f = e.files.find((x) => x.slot === k);
        return (
          <div key={k}>
            <label className="wave-picker91">
              <span>
                {loading
                  ? "Đang kiểm tệp…"
                  : urls[k]
                    ? "Đổi WAV " + k
                    : "Chọn WAV " + k}
              </span>
              <small>
                {urls[k]
                  ? names[k]
                  : f
                    ? "Đã lưu số đo · Chọn lại để nghe"
                    : "Chưa mở tệp"}
              </small>
              <input
                aria-label={"WAV " + k}
                type="file"
                accept=".wav"
                disabled={loading || !e.marker.trim()}
                onChange={(ev) => {
                  const file = ev.target.files?.[0];
                  ev.target.value = "";
                  if (file) void load(file, k);
                }}
              />
            </label>
            {urls[k] && (
              <audio
                controls
                key={urls[k]}
                aria-label={"Nghe " + k}
                src={urls[k]}
                ref={(n) => {
                  if (n) refs.current[i] = n;
                  else delete refs.current[i];
                }}
                onPlay={() =>
                  refs.current.forEach((n, j) => {
                    if (j !== i) n.pause();
                  })
                }
              />
            )}
            {urls[k] && f && (
              <ListeningTools
                key={"listen" + urls[k]}
                slot={k}
                stereo={f.channels === 2}
                expanded={measure === "stereo"}
                player={() => refs.current[i]}
              />
            )}
            {measure === "levels" && f && files[k] && (
              <LevelMeasurements
                key={"level" + urls[k]}
                file={files[k]}
                proof={f}
                saved={e.timing}
                save={(timing) => patch({ timing })}
              />
            )}
            {measure === "spectrum" && f && files[k] && (
              <SpectrumMeasurements
                key={urls[k]}
                file={files[k]}
                proof={f}
                saved={e.timing}
                save={(timing) => patch({ timing })}
              />
            )}
            {f && (
              <p>
                {k} · {f.seconds.toFixed(2)} s · {f.rate} Hz ·{" "}
                {f.peak
                  ? "đỉnh mẫu " + (20 * Math.log10(f.peak)).toFixed(1) + " dBFS"
                  : "im lặng"}{" "}
                · {urls[k] ? "đang mở" : "số đo đã lưu"}
                <WaveFormat proof={f} edges={edges} />
              </p>
            )}
          </div>
        );
      })}
      {(measure === "spectrum" || measure === "levels") && e.timing && (
        <div>
          <h3>
            {measure === "levels" ? "Mức đã ghi vào sổ" : "Phổ đã ghi vào sổ"}
          </h3>
          {e.timing.split("\n").map((line, i, all) => (
            <p key={i}>
              {line}{" "}
              <button
                type="button"
                onClick={() =>
                  patch({ timing: all.filter((_, j) => j !== i).join("\n") })
                }
              >
                Bỏ phép đo {i + 1}
              </button>
            </p>
          ))}
        </div>
      )}
      {urls.A && urls.B && (
        <div className="snav">
          <button
            onClick={() => {
              const node = refs.current[0];
              if (node) {
                node.currentTime = 0;
                void node.play().catch(() => warn("Chưa mở được bản A."));
              }
            }}
          >
            Nghe lại A từ đầu
          </button>
          {slots.map(
            (slot, i) =>
              urls[slot] && (
                <button
                  key={slot}
                  onClick={() => {
                    const position =
                      refs.current.find((n) => !n.paused)?.currentTime ?? 0;
                    const node = refs.current[i];
                    if (!node) return;
                    if (position >= node.duration)
                      return warn(
                        "Mốc nằm ngoài bản đích. Dừng rồi chọn vùng chung.",
                      );
                    node.currentTime = position;
                    void node
                      .play()
                      .catch(() =>
                        warn("Không phát được. Thử WAV PCM trên máy."),
                      );
                  }}
                >
                  So cùng mốc · {slot}
                </button>
              ),
          )}
          <button
            onClick={() => {
              const playing = refs.current.find((n) => !n.paused);
              if (!playing)
                return warn("Phát một bản rồi đánh dấu lúc đang nghe.");
              patch({
                marker: (
                  e.marker +
                  " · " +
                  playing.getAttribute("aria-label") +
                  " " +
                  playing.currentTime.toFixed(2) +
                  " s"
                ).slice(0, 400),
              });
            }}
          >
            Ghi mốc đang nghe
          </button>
        </div>
      )}
      {differentLengths(e.files) && (
        <p>
          Độ dài các bản khác nhau. Kiểm điểm đầu, vùng xuất và phần đuôi trước
          khi so. Không suy ra cùng tempo từ độ dài.
        </p>
      )}
      {warning && <p role="alert">{warning}</p>}
      <small>
        Ghi mốc trước để mở chọn tệp. WAV tối đa 96 MiB, 5 phút. Đỉnh mẫu toàn
        tệp, làm tròn 0,1 dB, không đo độ rõ hay chất lượng. Nghe lại ở mức nhỏ.
      </small>
      <button
        onClick={() =>
          refs.current.forEach((n) => {
            n.pause();
            n.currentTime = 0;
          })
        }
      >
        Dừng nghe
      </button>
    </>
  );
}

export function Groove({
  e,
  patch,
  wait,
}: {
  e: StudyLog;
  patch: (p: Partial<StudyLog>) => void;
  wait: (v: boolean) => void;
}) {
  const [a, first] = useState<File>(),
    [b, second] = useState<File>(),
    [status, say] = useState(""),
    [selected, selectBar] = useState(1);
  async function measure() {
    if (!a || !b) return;
    wait(true);
    try {
      const res = await fetch("/api/v1/self/groove?size=" + a.size, {
        method: "POST",
        headers: { "x-classroom": "1" },
        body: new Blob([a, b]),
        signal: AbortSignal.timeout(15000),
      });
      if (!res.ok) throw Error();
      const lines: string[] = await res.json();
      patch({ timing: lines.join("\n").slice(0, 5900) });
      say("Đã đo cặp này.");
    } catch {
      say(
        "Chưa so được cặp mới. Kiểm kênh, nhịp, tempo cố định và kick. Giữ số đo trước nếu có.",
      );
    } finally {
      wait(false);
    }
  }
  return (
    <details>
      <summary>So đầu nốt và độ ngân MIDI · tùy chọn</summary>
      Chỉ xuất bass kênh 2 và kick nốt 36 kênh 10 giữ nguyên. Tám ô 4/4 từ đầu,
      cùng tempo cố định, tối đa 256 nốt và 512 KiB mỗi bản. Ghép cùng cao độ
      trong ±1/8 phách. Thiếu MIDI thì chỉ mô tả điều nghe thấy, không kết luận
      nguồn gây che.
      {[first, second].map((set, i) => (
        <label key={i}>
          MIDI {i ? "B" : "A"}
          <input
            type="file"
            accept=".mid,.midi"
            disabled={!e.marker.trim()}
            onChange={(ev) => {
              set(ev.target.files?.[0]);
              say("Đã đổi tệp. Số đo cũ chưa cập nhật.");
            }}
          />
        </label>
      ))}
      <button disabled={!a || !b} onClick={measure}>
        Đo thay đổi
      </button>
      <p>{status || "Số đã lưu nếu có. Chọn lại cả cặp khi đo lại."}</p>
      {e.timing && (
        <>
          <p>{e.timing.split("\n")[0]}</p>
          {e.timing
            .split("\n")
            .slice(1)
            .map((_, i) => (
              <button
                key={i}
                aria-pressed={selected === i + 1}
                onClick={() => selectBar(i + 1)}
              >
                Ô {i + 1}
              </button>
            ))}
          <p aria-live="polite">{e.timing.split("\n")[selected]}</p>
          <details>
            <summary>Xem cả tám ô</summary>
            {e.timing
              .split("\n")
              .slice(1)
              .map((line, i) => (
                <p key={i}>{line}</p>
              ))}
          </details>
        </>
      )}
      Độ phân giải theo tick từng bản, ms làm tròn. Không đo đuôi tiếng thực hay
      chấm độ hay.
    </details>
  );
}
