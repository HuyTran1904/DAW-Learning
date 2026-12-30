import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import type { WaveProof, Catalog } from "./models";
import { request } from "./http";
import { answers, bookOf, jobs, withFields, type Desk } from "./work16";

export type FieldList = [string, string, string[]?][];
export function LegacyLink({ desk }: { desk: Desk }) {
  const [names, list] = useState<string[]>();
  const [selected, pick] = useState("");
  const [error, say] = useState("");
  const current = answers(desk.data).legacy;
  async function load() {
    say("");
    try {
      const catalog = await request<Catalog>("portfolio");
      list(catalog.items.map((row) => row.project));
    } catch {
      say("Không đọc được Portfolio. Kiểm tra kết nối và thử lại.");
    }
  }
  if (current)
    return (
      <div className="workBar">
        <span>Đã liên kết · {current}</span>
        <button
          onClick={() => desk.change(withFields(desk.data, { legacy: "" }))}
        >
          Gỡ liên kết trong nháp
        </button>
      </div>
    );
  return (
    <div>
      <button onClick={() => void load()}>Chọn hồ sơ từ Portfolio</button>
      {error && <span role="alert">{error}</span>}
      {names &&
        (!names.length ? (
          <p>Chưa có hồ sơ trong Portfolio. Bạn có thể làm tiếp với sổ này.</p>
        ) : (
          <div className="workBar">
            <label>
              Hồ sơ cũ cần liên kết
              <select value={selected} onChange={(e) => pick(e.target.value)}>
                <option value="">Chọn thủ công</option>
                {names.map((name) => (
                  <option key={name}>{name}</option>
                ))}
              </select>
            </label>
            <button
              disabled={!selected}
              onClick={() =>
                desk.change(withFields(desk.data, { legacy: selected }))
              }
            >
              Xác nhận liên kết
            </button>
            <small>
              Chỉ lưu tên tham chiếu khi lưu phiên bản. Hồ sơ cũ và tiến độ được
              giữ riêng.
            </small>
          </div>
        ))}
    </div>
  );
}
export function Fields({ desk, items }: { desk: Desk; items: FieldList }) {
  const v = answers(desk.data);
  return (
    <div className="workFields">
      {items.map(([key, label, options]) => {
        const props = {
          value: v[key] ?? "",
          onChange: (
            ev: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>,
          ) => desk.change(withFields(desk.data, { [key]: ev.target.value })),
        };
        return (
          <label key={key}>
            {label}
            {options ? (
              <select {...props}>
                <option value="">Chưa chọn</option>
                {options.map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            ) : (
              <input maxLength={700} {...props} />
            )}
          </label>
        );
      })}
    </div>
  );
}

export function LessonLink({ desk, id }: { desk: Desk; id: string }) {
  const key = desk.log?.key;
  return (
    <Link
      to={"/learn/self/" + id}
      state={
        key && { resumeStudy: true, book: bookOf(key), fromWork: key.kind }
      }
    >
      Mở bài {id}
      {key ? " · " + key.project : " độc lập"}
    </Link>
  );
}

export function Steps({ desk }: { desk: Desk }) {
  const { data, log, change } = desk;
  if (!log) return null;
  return (
    <nav className="workSteps" aria-label="Các bước dự án">
      {jobs[log.key.kind].steps.map((s, i) => (
        <button
          key={s}
          aria-current={data.stage === i ? "step" : undefined}
          onClick={() => {
            if (data.stage !== i) change({ ...data, stage: i });
          }}
        >
          {i + 1} · {s}
        </button>
      ))}
    </nav>
  );
}

export function Waves({
  desk,
  slots,
}: {
  desk: Desk;
  slots: WaveProof["slot"][];
}) {
  const area = useRef<HTMLElement>(null);
  const cue = answers(desk.data).cue ?? "";
  const [error, fail] = useState("");
  function stop() {
    area.current?.querySelectorAll("audio").forEach((el) => el.pause());
  }
  function listen(audio: HTMLAudioElement, proof: WaveProof) {
    const time = /^(\d{1,2}):([0-5]\d)$/.exec(cue.trim() || "0:00");
    if (!time) {
      fail("Nhập phút và hai chữ số giây, ví dụ 0:24.");
      return;
    }
    const seconds = Number(time[1]) * 60 + Number(time[2]);
    if (seconds >= proof.seconds) {
      fail("Mốc nằm ngoài bản " + proof.slot + ". Chọn mốc sớm hơn.");
      return;
    }
    stop();
    fail("");
    audio.currentTime = seconds;
    void audio.play().catch((error: unknown) => {
      if (!(error instanceof DOMException && error.name === "AbortError"))
        fail("Chưa phát được WAV. Kiểm tra định dạng và thiết bị nghe.");
    });
  }
  return (
    <section ref={area}>
      <h3>Kiểm bản xuất trên máy</h3>
      <p>
        Chọn WAV của bạn. Sổ chỉ giữ mã nhận diện và số đo. Độ dài và đỉnh tín
        hiệu không cho biết bản nào hay hơn. Cân mức nghe nhỏ rồi nghe lại cùng
        câu.
      </p>
      <div className="workBar">
        <label>
          Mốc phát chung (m:ss)
          <input
            placeholder="0:00"
            value={cue}
            maxLength={5}
            onChange={(e) => {
              fail("");
              stop();
              desk.change(withFields(desk.data, { cue: e.target.value }));
            }}
          />
        </label>
        <button onClick={stop}>Dừng nghe WAV</button>
        <small>
          Nếu bố cục đổi, tua riêng từng bản đến cùng câu. Chỉnh mức từng bản
          bằng thanh âm lượng.
        </small>
      </div>
      {error && <p role="alert">{error}</p>}
      <div className="workFields">
        {slots.map((slot) => (
          <Wave key={slot} desk={desk} slot={slot} listen={listen} />
        ))}
      </div>
    </section>
  );
}
function Wave({
  desk,
  slot,
  listen,
}: {
  desk: Desk;
  slot: WaveProof["slot"];
  listen: (audio: HTMLAudioElement, proof: WaveProof) => void;
}) {
  const { data, change } = desk;
  const [error, fail] = useState("");
  const [busy, wait] = useState(false);
  const [local, play] = useState<{ url: string; digest: string }>();
  const current = useRef(desk);
  const audio = useRef<HTMLAudioElement>(null);
  const proof = data.waves.find((w) => w.slot === slot);
  const controller = useRef<AbortController | undefined>(undefined);
  useEffect(() => {
    current.current = desk;
  }, [desk]);
  useEffect(() => {
    const player = audio.current;
    return () => {
      player?.pause();
      controller.current?.abort();
      if (local) URL.revokeObjectURL(local.url);
    };
  }, [local]);
  async function measure(file: File) {
    wait(true);
    fail("");
    desk.measuring(true);
    const abort = (controller.current = new AbortController());
    const timer = setTimeout(() => abort.abort(), 30000);
    try {
      const res = await fetch("/api/v1/self/wave?slot=" + slot, {
        method: "POST",
        headers: { "x-classroom": "1" },
        body: file,
        signal: abort.signal,
      });
      if (!res.ok) throw Error();
      const wave: WaveProof = await res.json();
      const now = current.current;
      if (abort.signal.aborted || now.busy || now.log !== desk.log)
        throw Error();
      const rest = now.data.waves.filter((w) => w.slot !== slot);
      if (rest.some((w) => w.digest === wave.digest)) {
        fail("Trùng nội dung dù đổi tên. Chọn một bản xuất khác.");
        return;
      }
      if (wave.digest !== proof?.digest)
        change({ ...now.data, waves: [...rest, wave] });
      play({ url: URL.createObjectURL(file), digest: wave.digest });
    } catch {
      fail("Chưa gắn tệp. Kiểm tra WAV và kết nối rồi chọn lại.");
    } finally {
      clearTimeout(timer);
      wait(false);
      desk.measuring(false);
    }
  }
  return (
    <div>
      <label>
        WAV {slot}
        <input
          type="file"
          accept=".wav"
          disabled={busy}
          onChange={(e) => {
            const file = e.target.files?.[0];
            e.target.value = "";
            if (file) void measure(file);
          }}
        />
      </label>
      {busy && <small role="status">Đang đo cục bộ…</small>}
      {error && <p role="alert">{error}</p>}
      {proof && (
        <>
          <small>
            {proof.seconds.toFixed(2)} giây · đỉnh {proof.peak.toFixed(3)} ·{" "}
            {proof.digest.slice(0, 8)}
            {proof.peak === 0
              ? " · Không có tín hiệu. Kiểm tra tuyến ra rồi xuất lại."
              : proof.seconds < 60 || proof.seconds > 90
                ? " · Ngoài đích 60–90 giây"
                : ""}
          </small>
          {local?.digest === proof.digest ? (
            <>
              <audio
                ref={audio}
                controls
                src={local.url}
                aria-label={"Bản " + slot}
                onError={() =>
                  fail("Không phát được WAV. Thử xuất lại ở định dạng PCM.")
                }
              />
              <button
                onClick={() => {
                  if (audio.current) listen(audio.current, proof);
                }}
              >
                Nghe {slot} từ mốc
              </button>
            </>
          ) : (
            <p>Chỉ còn số đo. Chọn lại WAV để nghe.</p>
          )}
        </>
      )}
    </div>
  );
}
