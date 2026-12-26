import { StudioRibbon } from "./StudioRibbon";
import { useEffect, useState, useRef } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { usePlayer } from "./audio";
import { request } from "./http";
import type { Room, State, Outcome, Project, Score } from "./models";
import { lanes, song, wav, saveBlob } from "./song";
import { download, Piano } from "./Roll";

const tasks = [
  [
    "clap",
    "Đặt clap vào phách 2 và 4",
    "Tắt bước 14, bật bước 13. Trong Channel Rack của FL Studio, đếm từ 1 và đối chiếu các ô 5 và 13.",
  ],
  [
    "split",
    "Tách hi-hat khỏi pattern Clap",
    "Tách HiHat rồi nghe từng bè. Trong FL Studio, đặt pattern hi-hat riêng song song với clap trên Playlist.",
  ],
  [
    "mute",
    "Tìm tiếng bị tắt",
    "Nghe riêng từng bè, tìm mute trên Clap và bật lại. Kiểm tra cả Playlist và Mixer trong FL Studio.",
  ],
  [
    "bass",
    "Sửa đuôi bass",
    "Mở Piano Roll, đổi độ dài nốt La đầu thành 2400 tick. Trong FL Studio, kéo cạnh phải về phách 2.",
  ],
  [
    "arrange",
    "Phối bốn ô nhịp",
    "Đặt Clap ở ô 1–3. Nhân bản pattern, thêm Kick ở bước 16 và đặt bản mới ở ô 4. Trong FL Studio, dùng Playlist ở chế độ SONG.",
  ],
  ["free", "Tự luyện", "Tạo pattern, đặt clip và thử nghe ở PAT rồi SONG."],
];
export function Studio({ refresh }: { refresh: () => void }) {
  const [params, set] = useSearchParams();
  const task = tasks.find(([key]) => key === params.get("task")) || tasks[0];
  const style = params.get("style") === "Trap" ? "Trap" : "R&B";
  return (
    <>
      <Link to="/practice">← Luyện tập</Link>
      <StudioRibbon kind="studio" title="Thực hành DAW" />
      <div className="tools studioLinks">
        <Link to="/studio/analyze">AI Coach · Phân tích bài của tôi</Link>
        <Link to="/studio/history">Lịch sử dự án</Link>
        <Link to="/studio/compare">Đối chiếu A/B và ABX</Link>
        <Link to="/studio/arrange">Phối theo từng bè</Link>
        <Link to="/studio/fl">Sơ đồ FL Studio và bài nghe</Link>
        <Link to="/studio/sound">Phòng nghe nhạc cụ · A/B/X</Link>
        <Link to="/studio/stems">Phân tích stem</Link>
        <Link to="/studio/portfolio">Portfolio và bàn giao</Link>
      </div>

      <small>
        Mô phỏng để học · Không đọc hoặc ghi FLP. Mẫu chỉ là yêu cầu của bài.
      </small>
      <div className="tools">
        <label>
          Nhiệm vụ
          <select
            value={task[0]}
            onChange={(e) => set({ task: e.target.value, style })}
          >
            {tasks.map(([k, title]) => (
              <option key={k} value={k}>
                {title}
              </option>
            ))}
          </select>
        </label>
        <label>
          Phong cách
          <select
            value={style}
            onChange={(e) => set({ task: task[0], style: e.target.value })}
          >
            <option>R&amp;B</option>
            <option>Trap</option>
          </select>
        </label>
      </div>
      <Workspace
        key={task[0] + style}
        task={task}
        style={style}
        refresh={refresh}
      />
    </>
  );
}
function Workspace({
  task,
  style,
  refresh,
}: {
  task: string[];
  style: string;
  refresh: () => void;
}) {
  const [key, title, hint] = task,
    url = "studio/" + key;
  const player = usePlayer();
  const [exportRate, setExportRate] = useState<44100|48000>(48000);
  const [room, set] = useState<Room>(),
    [busy, wait] = useState(false),
    [status, say] = useState(""),
    [error, warn] = useState("");
  const [roll, open] = useState(false),
    attempt = useRef("");
  function load() {
    request<Room>(url + "?style=" + encodeURIComponent(style))
      .then(set)
      .catch(() => say("Không mở được dự án"));
  }
  useEffect(load, [url, style]);
  if (!room)
    return status ? (
      <button onClick={load}>Thử lại</button>
    ) : (
      <p>Đang mở phòng…</p>
    );
  const { draft, target, initial, last } = room,
    project = draft.project;
  const { patterns, clips, active, mixer, mode } = project;
  const part = patterns[active],
    score = part.score;
  const playback = song(project);
  async function loadFile(file: File) {
    if (!file.size || file.size > 65536) {
      warn("Chọn tệp từ 1 byte đến 64 KiB.");
      return;
    }
    try {
      const isMidi = /\.midi?$/i.test(file.name);
      const response = await fetch(
        "/api/v1/studio/import/" +
          (isMidi ? "midi?style=" + encodeURIComponent(style) : "project"),
        {
          method: "POST",
          headers: {
            "x-classroom": "1",
            "content-type": isMidi ? "audio/midi" : "application/json",
          },
          body: file,
        },
      );
      if (!response.ok) throw Error();
      const checked: Project = await response.json();
      if (checked.style !== style) {
        warn("Chọn phong cách " + checked.style + " trước khi mở lại.");
        return;
      }
      if (confirm("Thay bản nháp đang mở bằng tệp đã kiểm tra?")) {
        open(false);
        await update(checked);
      }
    } catch {
      warn("Không mở được tệp. Kiểm tra định dạng, PPQ và kênh MIDI.");
    }
  }
  async function update(next: Project) {
    if (!room || busy) return;
    player.stop();
    attempt.current = "";
    warn("");
    wait(true);
    const local = { project: next, revision: draft.revision };
    set({ ...room, draft: local, last: null });
    say("Đang lưu…");
    try {
      const saved = await request<State>(url, "PUT", local);
      set({ ...room, draft: saved, last: null });
      say("Đã lưu dự án");
    } catch (e) {
      say(
        e instanceof Error && e.message === "conflict"
          ? "Xung đột · Tải lại để dùng bản đã lưu"
          : "Chưa lưu",
      );
    } finally {
      wait(false);
    }
  }
  function change(fn: (copy: Project) => void) {
    if (busy) return;
    const copy = structuredClone(project);
    fn(copy);
    void update(copy);
  }
  function play(p: Project, label: string) {
    const s = song(p);
    if (!s.notes.length) {
      player.stop();
      warn("Không có tín hiệu. Kiểm tra clip, mute, solo và âm lượng.");
      return;
    }
    warn("");
    player.play(s, label);
  }
  function step(lane: number, i: number) {
    change((p) => {
      const notes = p.patterns[active].score.notes;
      const index = notes.findIndex(
        (n) => n.track === lanes[lane] && n.tick === 600 * i,
      );
      if (index >= 0) notes.splice(index, 1);
      else
        notes.push({
          track: lanes[lane],
          pitch: [36, 39, 42, 33][lane],
          tick: i * 600,
          length: lane === 3 ? Math.min(2400, 9600 - i * 600) : 400,
          velocity: lane === 2 && i % 2 ? 68 : 96,
        });
    });
  }
  function add(kind: string) {
    change((p) => {
      const copy = structuredClone(part);
      copy.name =
        kind === "split" ? "HiHat" : "Pattern " + (patterns.length + 1);
      if (kind === "new") copy.score.notes = [];
      if (kind === "split") {
        copy.score.notes = copy.score.notes.filter((n) => n.track === "HiHat");
        p.patterns[active].score.notes = score.notes.filter(
          (n) => n.track !== "HiHat",
        );
        p.clips.push(
          ...clips
            .filter((c) => c.pattern === active)
            .map((c) => ({ ...c, pattern: patterns.length })),
        );
      }
      p.active = p.patterns.length;
      p.patterns.push(copy);
    });
  }
  async function submit() {
    if (!room) return;
    player.stop();
    wait(true);
    warn("");
    attempt.current ||= crypto.randomUUID();
    try {
      const result = await request<Outcome>(url + "/check", "POST", {
        state: draft,
        attempt_id: attempt.current,
      });
      set({ ...room, last: result });
      refresh();
    } catch {
      warn("Không ghi được kết quả. Thử lại.");
    } finally {
      wait(false);
    }
  }
  function piano(next: Score) {
    if (next.ppq !== 2400 || next.notes.some((n) => n.track === "Piano")) {
      warn("Phòng DAW chỉ nhận bộ trống và bass, PPQ 2400.");
      return;
    }
    change((p) => {
      p.patterns[active].score = next;
      p.patterns.forEach((x) => (x.score.bpm = next.bpm));
    });
  }
  const canCheck =
    !last &&
    key !== "free" &&
    !status.startsWith("Xung") &&
    status !== "Chưa lưu";
  return (
    <>
      <details>
        <summary>Gợi ý · {title}</summary>
        <p>{hint}</p>
      </details>
      <p role="status">{status}</p>
      {status === "Chưa lưu" && (
        <button onClick={() => update(project)}>Thử lưu lại</button>
      )}
      {player.deviceError && <p role="alert">{player.deviceError}</p>}
      {error && <p role="alert">{error}</p>}
      {!roll && (
        <div className="tools">
          <button
            aria-pressed={player.playing === "Mẫu"}
            onClick={() => play(target, "Mẫu")}
          >
            Nghe mẫu
          </button>
          <button className="on" onClick={() => play(project, "mine")}>
            {player.playing === "mine" ? "Dừng" : "Phát"} {mode}
          </button>
          <button onClick={player.stop}>Dừng âm</button>
          <meter
            aria-label="Mức tín hiệu"
            min="0"
            max="1"
            value={player.level}
          />
          <div className="ledMeterStrip" aria-hidden="true">
            {Array.from({ length: 12 }, (_, idx) => {
              const threshold = (idx + 1) / 14;
              const lit = player.level >= threshold;
              const zone = idx >= 10 ? "hot" : idx >= 7 ? "warm" : "safe";
              return (
                <span
                  key={idx}
                  className={`ledSeg ${zone}${lit ? " lit" : ""}`}
                />
              );
            })}
          </div>
          <small>
            {score.bpm} BPM · {playback.notes.length} nốt
          </small>
        </div>
      )}
      <fieldset className="room" disabled={busy}>
        <div className="tools">
          {(["PAT", "SONG"] as const).map((m) => (
            <button
              key={m}
              aria-pressed={mode === m}
              onClick={() => change((p) => (p.mode = m))}
            >
              {m}
            </button>
          ))}
          <button
            onClick={() => {
              player.stop();
              open(!roll);
            }}
          >
            {roll ? "Về lưới bước" : "Piano Roll"}
          </button>
        </div>
        {roll ? (
          <Piano
            score={score}
            initial={initial.patterns[0].score}
            target={target.patterns[0].score}
            busy={busy}
            save={piano}
          />
        ) : (
          <>
            <div className="tools">
              <label>
                Pattern
                <select
                  value={active}
                  onChange={(e) => change((p) => (p.active = +e.target.value))}
                >
                  {patterns.map((part, i) => (
                    <option key={i} value={i}>
                      {part.name}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Tên pattern
                <input
                  key={part.name}
                  defaultValue={part.name}
                  maxLength={48}
                  onBlur={(e) => {
                    const name = e.target.value.trim();
                    if (name && name !== part.name)
                      change((p) => (p.patterns[active].name = name));
                  }}
                />
              </label>
            </div>
            <div className="tools">
              <button
                disabled={patterns.length >= 12}
                onClick={() => add("new")}
              >
                Tạo mới
              </button>
              <button
                disabled={patterns.length >= 12}
                onClick={() => add("copy")}
              >
                Nhân bản pattern
              </button>
              <button
                disabled={
                  patterns.length >= 12 ||
                  !score.notes.some((n) => n.track === "HiHat")
                }
                onClick={() => add("split")}
              >
                Tách HiHat
              </button>
            </div>
            <div className="scroll">
              <div className="grid">
                <small>Bước</small>
                {Array.from({ length: 16 }, (_, i) => (
                  <small key={i}>{i + 1}</small>
                ))}
                {lanes.map((lane, l) => (
                  <div key={lane} className="lane">
                    <small>{lane}</small>
                    {Array.from({ length: 16 }, (_, i) => {
                      const on = score.notes.some(
                        (n) => n.track === lane && n.tick === i * 600,
                      );
                      const beatAlt = Math.floor(i / 4) % 2 === 1;
                      return (
                        <button
                          key={i}
                          className={
                            [
                              on ? (l % 2 ? "Clap" : "Kick") : "",
                              on ? `track-${lane}` : "",
                              beatAlt ? "beatGroupAlt" : "",
                            ]
                              .filter(Boolean)
                              .join(" ")
                          }
                          aria-pressed={on}
                          aria-label={lane + " bước " + (i + 1)}
                          onClick={() => step(l, i)}
                        >
                          {on ? "●" : ""}
                        </button>
                      );
                    })}
                  </div>
                ))}
                {player.playing && (
                  <i
                    style={{
                      left:
                        "calc(56px + (100% - 56px) * " +
                        ((player.position * (mode === "SONG" ? 4 : 1)) % 1) +
                        ")",
                    }}
                  />
                )}
              </div>
            </div>
            <h3>Trộn âm</h3>
            {lanes.map((lane, i) => (
              <div key={lane} className="tools mix">
                <b>{lane}</b>
                <button
                  aria-label={"Mute " + lane}
                  aria-pressed={mixer[i].mute}
                  onClick={() =>
                    change((p) => (p.mixer[i].mute = !mixer[i].mute))
                  }
                >
                  {mixer[i].mute ? "Đã tắt" : "Mute"}
                </button>
                <button
                  aria-label={"Solo " + lane}
                  aria-pressed={mixer[i].solo}
                  onClick={() =>
                    change((p) => (p.mixer[i].solo = !mixer[i].solo))
                  }
                >
                  {mixer[i].solo ? "Đang solo" : "Solo"}
                </button>
                <input
                  aria-label={"Âm lượng " + lane}
                  type="number"
                  min="0"
                  max="100"
                  key={mixer[i].volume}
                  defaultValue={mixer[i].volume}
                  onBlur={(e) => {
                    const v = Math.min(
                      100,
                      Math.max(0, Math.round(+e.target.value)),
                    );
                    if (v !== mixer[i].volume)
                      change((p) => (p.mixer[i].volume = v));
                  }}
                />
              </div>
            ))}
            <h3>Playlist · 4 ô nhịp</h3>
            <div className="playlist">
              {[0, 1, 2, 3].map((bar) => (
                <div
                  key={bar}
                  className={
                    player.playing &&
                    mode === "SONG" &&
                    Math.floor(player.position * 4) === bar
                      ? "hot"
                      : ""
                  }
                >
                  <b>Ô {bar + 1}</b>
                  {clips.map(
                    (clip, i) =>
                      clip.bar === bar && (
                        <div className="clip" key={i}>
                          {patterns[clip.pattern].name}
                          <label>
                            Độ dài
                            <select
                              value={clip.length}
                              onChange={(e) =>
                                change(
                                  (p) => (p.clips[i].length = +e.target.value),
                                )
                              }
                            >
                              {[1, 2, 3, 4].map((n) => (
                                <option key={n} value={n * 2400}>
                                  {n} phách
                                </option>
                              ))}
                            </select>
                          </label>
                          <div className="tools">
                            <button
                              aria-label="Sang ô trước"
                              disabled={!bar}
                              onClick={() => change((p) => p.clips[i].bar--)}
                            >
                              ←
                            </button>
                            <button
                              aria-label="Sang ô sau"
                              disabled={bar === 3}
                              onClick={() => change((p) => p.clips[i].bar++)}
                            >
                              →
                            </button>
                          </div>
                          <button
                            disabled={bar === 3 || clips.length >= 24}
                            onClick={() =>
                              change((p) =>
                                p.clips.push({ ...clip, bar: bar + 1 }),
                              )
                            }
                          >
                            Nhân clip
                          </button>
                          <button
                            onClick={() => change((p) => p.clips.splice(i, 1))}
                          >
                            Xóa clip
                          </button>
                        </div>
                      ),
                  )}
                  <button
                    disabled={clips.length >= 24}
                    onClick={() =>
                      change((p) =>
                        p.clips.push({ pattern: active, bar, length: 9600 }),
                      )
                    }
                  >
                    Đặt ô {bar + 1}
                  </button>
                </div>
              ))}
            </div>
          </>
        )}
        <div className="tools">
          <button
            onClick={() => {
              if (confirm("Làm lại từ đầu?")) {
                open(false);
                void update(initial);
              }
            }}
          >
            Làm lại nhiệm vụ
          </button>
          <label>WAV · PCM 24 bit
            <select value={exportRate} onChange={e=>setExportRate(e.target.value==="44100"?44100:48000)}>
              <option value={44100}>44,1 kHz</option><option value={48000}>48 kHz</option>
            </select>
          </label>
          <button
            disabled={!playback.notes.length}
            onClick={() => saveBlob(wav(project,exportRate), "daw.wav")}
          >
            Xuất WAV
          </button>
          <details>
            <summary>Tải từng bè cùng mốc</summary>
            <p>Giữ nguyên bộ trộn giữa các lần tải. Trong Playlist của FL Studio, đặt các WAV tại cùng điểm đầu, không cắt phần im lặng. Chỉ xuất bè đang bật trong {mode}.</p>
            {lanes.map(lane=><button key={lane} disabled={!playback.notes.some(n=>n.track===lane)}
              onClick={()=>saveBlob(wav(project,exportRate,lane),mode+"-"+lane+".wav")}>Tải bè {lane}</button>)}
          </details>
          <button
            disabled={!playback.notes.length}
            onClick={() =>
              download("studio/export/midi", project, "daw.mid").catch(() =>
                warn("Không xuất được MIDI. Kiểm tra nốt chồng."),
              )
            }
          >
            Xuất MIDI {mode}
          </button>
          <button
            onClick={() =>
              saveBlob(
                new Blob([JSON.stringify(project)], {
                  type: "application/json",
                }),
                "project.json",
              )
            }
          >
            Xuất dự án
          </button>
        </div>
        <label>
          Mở lại dự án hoặc MIDI
          <input
            type="file"
            accept=".json,.mid,.midi"
            onChange={(e) => {
              const file = e.target.files?.[0];
              e.target.value = "";
              if (file) void loadFile(file);
            }}
          />
        </label>
        <small>
          Tối đa 64 KiB. MIDI 4/4, 2400 PPQ, tối đa 4 ô, kênh 10 cho trống và 2
          cho bass. MIDI giữ nốt đã phối. JSON giữ cả pattern và bộ trộn.
        </small>
        {canCheck && (
          <button className="cta" onClick={submit}>
            Kiểm tra nhiệm vụ
          </button>
        )}
      </fieldset>
      {last && (
        <section>
          <h3>{last.passed ? "Đạt mục tiêu bài này" : "Cần thử lại"}</h3>
          <p>{last.message}</p>
          <p>
            Chỉ so với mẫu bài này. Nghe lại từng bè trong SONG.{" "}
            {last.xp ? "+" + last.xp + " XP" : ""}
          </p>
        </section>
      )}
    </>
  );
}
