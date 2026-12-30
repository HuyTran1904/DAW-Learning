import { useAudition } from "./AudioSession";
import { repeats } from "./practice17";
import { localDate, localDay } from "./studyReview";
import { Link } from "react-router-dom";
import { useState, useLayoutEffect, useRef } from "react";
import { answers, withFields, type Desk } from "./work16";
import {
  available,
  qualifies,
  inRange,
  durationError,
  valid,
} from "./evidence17";
import { localProof } from "./localWave17";

export function DeliveryFiles({ desk }: { desk: Desk }) {
  const v = answers(desk.data);
  const [error, fail] = useState("");
  const latest = useRef(desk);
  const active = useRef<{
    controller: AbortController;
    role: string;
    book: Desk["log"];
  } | null>(null);
  const setDelivery = desk.setDelivery;
  useLayoutEffect(() => {
    latest.current = desk;
  }, [desk]);
  useLayoutEffect(() => {
    fail("");
    return () => {
      const job = active.current;
      if (job) {
        active.current = null;
        job.controller.abort();
        setDelivery(false);
      }
    };
  }, [
    setDelivery,
    desk.log,
    desk.data.stage,
    v.finalRevision,
    v.finalSlot,
    v.finalDigest,
  ]);
  async function verify(file: File, key: string) {
    active.current?.controller.abort();
    const job = (active.current = {
      controller: new AbortController(),
      role: key,
      book: desk.log,
    });
    const current = () =>
      active.current === job &&
      job.role === key &&
      latest.current.log === job.book;
    const timer = setTimeout(() => job.controller.abort(), 30000);
    setDelivery(true);
    fail("");
    try {
      const proof = await localProof(file, "A", job.controller.signal);
      if (!current() || job.controller.signal.aborted) return;
      if (durationError(proof) || !proof.peak)
        throw Error(
          "Tệp im lặng hoặc ngoài 60–90 giây. Kiểm tra đầu ra Master và vùng xuất rồi mở lại.",
        );
      latest.current.change(
        withFields(latest.current.data, { [key]: proof.digest }),
      );
    } catch (e) {
      if (current())
        fail(
          e instanceof Error && !(e instanceof DOMException)
            ? e.message
            : "Chưa đo được, hãy chọn lại WAV.",
        );
    } finally {
      clearTimeout(timer);
      if (current()) {
        active.current = null;
        setDelivery(false);
      }
    }
  }
  return (
    <details>
      <summary>Đối chiếu hai tệp giao trên máy</summary>
      <p>
        Chỉ kiểm trùng nội dung. Tự mở trong FL Studio và nghe riêng bản tập từ
        đầu đến cuối để tìm giọng còn sót.
      </p>
      <div className="workFields">
        {["vocalFile", "instrumentalFile"].map((key, i) => (
          <label className="pick17" key={key}>
            {i ? "Tệp tập không giọng" : "Tệp có giọng"}
            <span aria-hidden="true">{v[key] ? "Đã đo" : "Chọn WAV"}</span>
            <input
              disabled={desk.busy || (desk.reading && !desk.deliveryBusy)}
              type="file"
              accept=".wav"
              onChange={(e) => {
                const f = e.target.files?.[0];
                e.target.value = "";
                if (f) void verify(f, key);
              }}
            />
          </label>
        ))}
      </div>
      {error && <p role="alert">{error} Giữ nguyên lần đo trước.</p>}
      <p>
        {!v.vocalFile || !v.instrumentalFile
          ? "Chưa đối chiếu đủ hai tệp"
          : v.vocalFile === v.instrumentalFile
            ? "Trùng nội dung dù đổi tên. Xuất lại đúng hai bản."
            : "Hai mã nội dung khác nhau. Chưa xác minh có hay không có giọng."}
      </p>
    </details>
  );
}
export function EvidencePanel({ desk }: { desk: Desk }) {
  const { data, log } = desk;
  const c = log?.key.kind === "brief" && data.stage === 4;
  const { remaining } = useAudition(desk, c);
  if (!log) return null;
  const kind = log.key.kind,
    brief = kind === "brief",
    v = answers(data),
    n = log.versions.length;
  const ab = brief ? v.region : v.marker;
  const hasC =
    brief && !!(v.after || v.changed || data.waves.some((w) => w.slot === "C"));
  const staleAB =
    !v.refAB &&
    !!(v.take || v.choice || log.versions.some((r) => answers(r.data).refAB));
  const staleC = !v.refC && hasC;
  function jump(c: boolean) {
    const stage = brief && !c ? 2 : 4;
    if (data.stage !== stage) desk.change({ ...data, stage });
    requestAnimationFrame(() => {
      const r = document.getElementById("compare17");
      r?.focus();
      r?.dispatchEvent(new Event("revisit"));
    });
  }

  const ref = c ? "refC" : "refAB";
  const ok =
    !remaining.length &&
    available(data, kind, c) &&
    (!c || Number(v.refAB) <= n);
  return (
    <aside className="workCard evidence17">
      <strong>Căn cứ cho quyết định</strong>
      <p>
        {v.refAB
          ? "A/B · nhận xét tự ghi sau nghe ở bản " + v.refAB
          : qualifies(data, kind, false)
            ? "Đã ghi so sánh trong DAW · tự khai"
            : "Ghi mốc, điều nghe được và đánh đổi để so A/B."}
        {v.refC &&
          " · C so với " +
            v.take.at(-1) +
            " của bản " +
            v.refAB +
            " · nhận xét ở bản " +
            v.refC}
      </p>
      {!data.waves.length ? (
        <p>Chưa đối chiếu với tệp. Chọn WAV A và B để nghe trên máy.</p>
      ) : (
        <p>
          {data.waves
            .map((w) => {
              const found = log.versions.find((r) =>
                r.data.waves.some(
                  (f) => f.slot === w.slot && w.digest === f.digest,
                ),
              );
              return (
                w.slot +
                (found ? " đo từ bản " + found.revision : " mới đo, chưa lưu") +
                (durationError(w)
                  ? " · ngoài đề 60–90 giây, kiểm vùng xuất trong Playlist"
                  : "")
              );
            })
            .join("  /  ")}{" "}
          · Số đo lưu cục bộ, chưa xác minh độc lập.
        </p>
      )}
      {((ab && !inRange(v, data.waves, false, kind)) ||
        (hasC && !inRange(v, data.waves, true, kind))) && (
        <p className="caution17">
          Kiểm m:ss trên từng tệp. Mốc phải trước cuối bản và dưới 1:30. Hai mốc
          của vòng sửa phải khác nhau.
        </p>
      )}
      {staleAB && !!data.waves.length && (
        <p className="caution17">
          Chưa xác định bản đã nghe. Cặp A/B, mốc hoặc lựa chọn chưa gắn với
          nhận xét hiện tại. Giữ ghi chú cũ để tham khảo.{" "}
          <button disabled={desk.busy} onClick={() => jump(false)}>
            Kiểm lại A/B {valid(ab, 90) ? ab : ""}
          </button>
        </p>
      )}
      {staleC && !!data.waves.length && (
        <p className="caution17">
          {v.refPack && v.finalSlot
            ? "Cần nghe lại C. Gói đã chốt vẫn giữ lần tự kiểm riêng."
            : "Cần nghe lại C và kiểm lại gói giao."}{" "}
          Bản gốc, C hoặc mốc chưa khớp kết luận đã lưu.{" "}
          <button disabled={desk.busy} onClick={() => jump(true)}>
            Kiểm lại C {valid(v.changed, 90) ? v.changed : ""}
          </button>
        </p>
      )}
      {(data.stage === (brief ? 2 : 4) || c) && !v[ref] && (
        <>
          <p>
            {c
              ? "Chọn A hoặc B, lưu nhận xét A/B trước. So với C ở hai mốc, ghi cả tác dụng phụ và lý do giữ hoặc bỏ."
              : "Gắn hai WAV đúng đề và ghi đủ nhận xét. Xác nhận sau khi tự nghe cùng câu."}
          </p>
          {!!remaining.length && (
            <p className="remaining17">
              Cần phát · {remaining.join(", ")}. Bấm nghe mốc rồi chuyển bản.
              Chỉ bạn mới xác nhận điều nghe thấy.
            </p>
          )}
          <button
            disabled={!ok || desk.busy || desk.reading}
            onClick={() =>
              desk.change(withFields(data, { [ref]: String(n + 1) }))
            }
          >
            Gắn nhận xét sau nghe {c ? "C" : "A/B"} vào bản sẽ lưu
          </button>
        </>
      )}
      {Number(v[ref]) > n && <p>Liên kết đang ở nháp. Lưu để giữ mốc này.</p>}
      {repeats(log).map((t) => (
        <p key={t.label}>
          <Link to={"/progress/calendar?day=" + localDay(t.at)}>
            Ôn sau {t.label}
          </Link>{" "}
          · {localDate(t.at)} · {t.task}
        </p>
      ))}
    </aside>
  );
}
