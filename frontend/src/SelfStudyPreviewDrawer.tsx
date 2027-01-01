import { useCallback, useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { Check, Headphones, X } from "lucide-react";
import { Duration } from "./StudyHome";
import { modes, phases, root } from "./studyLabels";
import { StudyProgress } from "./StudyPortfolio";
import type { Notebook, RecordEntry, UnitCard } from "./models";

const LEVEL_FREQS: Record<number, number[]> = {
  0: [261.63, 329.63, 392.0, 523.25], // C Maj
  1: [220.0, 261.63, 329.63, 392.0], // Am7
  2: [174.61, 220.0, 261.63, 329.63], // Fmaj7
  3: [196.0, 246.94, 293.66, 392.0], // G6
  4: [293.66, 349.23, 440.0, 523.25], // Dm7
  5: [246.94, 293.66, 369.99, 440.0], // Bm7
};

export function useCalmAudioPreview() {
  const [playingId, setPlayingId] = useState<string | null>(null);
  const ctxRef = useRef<AudioContext | null>(null);
  const timerRef = useRef<number | null>(null);

  const stop = useCallback(() => {
    if (timerRef.current !== null) {
      window.clearTimeout(timerRef.current);
      timerRef.current = null;
    }
    if (ctxRef.current) {
      void ctxRef.current.close().catch(() => {});
      ctxRef.current = null;
    }
    setPlayingId(null);
  }, []);

  useEffect(() => stop, [stop]);

  const toggle = useCallback(
    (id: string, level: number) => {
      if (playingId === id) {
        stop();
        return;
      }
      stop();
      if (typeof AudioContext === "undefined") return;
      try {
        const ctx = new AudioContext();
        ctxRef.current = ctx;
        const notes = LEVEL_FREQS[level % 6] || LEVEL_FREQS[0];
        const now = ctx.currentTime + 0.03;
        const master = ctx.createGain();
        master.gain.setValueAtTime(0.14, now);
        master.connect(ctx.destination);

        notes.forEach((freq, i) => {
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          osc.type = i === 0 ? "triangle" : "sine";
          osc.frequency.setValueAtTime(freq, now + i * 0.18);
          gain.gain.setValueAtTime(0.0001, now + i * 0.18);
          gain.gain.linearRampToValueAtTime(0.28, now + i * 0.18 + 0.03);
          gain.gain.exponentialRampToValueAtTime(0.0008, now + i * 0.18 + 0.85);
          osc.connect(gain);
          gain.connect(master);
          osc.start(now + i * 0.18);
          osc.stop(now + i * 0.18 + 0.9);
        });

        setPlayingId(id);
        timerRef.current = window.setTimeout(() => {
          stop();
        }, 1750);
      } catch {
        setPlayingId(null);
      }
    },
    [playingId, stop],
  );

  return { playingId, toggle, stop };
}

export function SelfStudyPreviewDrawer({
  unit,
  checked,
  due,
  lastEntry,
  style,
  resume,
  catalogSearch,
  isPlaying,
  onTogglePlay,
  onToggleCheck,
  onClose,
}: {
  unit: UnitCard | null;
  checked: boolean;
  due: boolean;
  lastEntry?: RecordEntry;
  style: string;
  resume?: { resumeStudy: boolean; book?: Notebook; fromWork?: string };
  catalogSearch: string;
  isPlaying: boolean;
  onTogglePlay: () => void;
  onToggleCheck: () => void;
  onClose: () => void;
}) {
  if (!unit) return null;
  const href =
    root + "/" + unit.id + (style ? "?style=" + encodeURIComponent(style) : "");

  return (
    <div
      className="calmSelfOverlay"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <aside
        className="calmSelfDrawer"
        role="dialog"
        aria-modal="true"
        aria-label={"Xem nhanh bài " + unit.id}
      >
        <div className="calmDrawerHead">
          <span className="calmDrawerEyebrow studioMono">
            CẤP {unit.level} · {unit.id}
          </span>
          <button
            type="button"
            className="calmDrawerCloseBtn"
            aria-label="Đóng ngăn xem nhanh"
            onClick={onClose}
          >
            <X />
          </button>
        </div>

        <div className="calmDrawerBody">
          <h2 className="calmDrawerTitle">{unit.goal}</h2>
          <p className="calmDrawerModule">{unit.module}</p>

          <div className="calmDrawerMetaRow studioMono">
            <span>
              <Duration card={unit} />
            </span>
            <span>·</span>
            <span>{modes[unit.mode]}</span>
          </div>

          <div className="calmDrawerBlock">
            <span className="calmDrawerBlockLabel">MỤC TIÊU BÀI HỌC</span>
            <p>{unit.listen}</p>
          </div>

          <div className="calmDrawerStatusCard">
            <div>
              <span className="calmDrawerBlockLabel">TRẠNG THÁI TỰ KIỂM</span>
              <strong>
                {checked
                  ? "Đã tự kiểm"
                  : due
                    ? "Đến hạn ôn lại"
                    : lastEntry
                      ? phases[lastEntry.entry.state]
                      : "Chưa đánh dấu"}
              </strong>
            </div>
            <button
              type="button"
              className={"calmDrawerCheckBtn" + (checked ? " isDone" : "")}
              onClick={onToggleCheck}
            >
              <Check />
              <span>{checked ? "Đã xong" : "Đánh dấu"}</span>
            </button>
          </div>

          <button
            type="button"
            className={"calmDrawerAudioBtn" + (isPlaying ? " isPlaying" : "")}
            onClick={onTogglePlay}
          >
            {isPlaying ? (
              <span className="calmMiniWaves" aria-hidden="true">
                <i />
                <i />
                <i />
              </span>
            ) : (
              <Headphones />
            )}
            <span>{isPlaying ? "Đang phát mẫu…" : "Nghe thử âm mẫu"}</span>
          </button>

          {unit.prior && (
            <p className="calmDrawerPriorNote">
              Bài nối tiếp sau:{" "}
              <Link
                to={root + "/" + unit.prior}
                state={{ ...resume, catalogSearch }}
                onClick={onClose}
              >
                {unit.prior} →
              </Link>
            </p>
          )}
        </div>

        <div className="calmDrawerFooter">
          <Link
            className="calmSelfPrimaryBtn calmDrawerOpenCta"
            to={href}
            state={{ ...resume, catalogSearch }}
            onClick={() => {
              try {
                sessionStorage.setItem("catalog11", unit.id);
              } catch {
                /* optional */
              }
            }}
          >
            <span>Mở bài học</span>
            <span className="ctaArrow" aria-hidden="true">
              →
            </span>
          </Link>
        </div>
      </aside>
    </div>
  );
}

export function SelfStudyNotebookModal({
  open,
  book,
  formNode,
  rows,
  onCloseBook,
  onClose,
  renderHistory,
}: {
  open: boolean;
  book?: Notebook;
  formNode?: React.ReactNode;
  rows: RecordEntry[];
  onCloseBook?: () => void;
  onClose: () => void;
  renderHistory: (row: RecordEntry) => React.ReactNode;
}) {
  if (!open) return null;
  return (
    <div
      className="calmSelfOverlay isCenter"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        className="calmSelfModal"
        role="dialog"
        aria-modal="true"
        aria-label="Hồ sơ và sổ tự học trên máy"
      >
        <div className="calmModalHead">
          <div>
            <span className="calmDrawerEyebrow studioMono">
              SỔ TỰ HỌC CỤC BỘ
            </span>
            <h2>Hồ sơ &amp; Sổ trên máy</h2>
          </div>
          <button
            type="button"
            className="calmDrawerCloseBtn"
            aria-label="Đóng hộp thoại sổ"
            onClick={onClose}
          >
            <X />
          </button>
        </div>

        <div className="calmModalBody">
          {book ? (
            <div className="calmActiveBookBar">
              <div>
                <small>Đang mở sổ</small>
                <strong>
                  {book.profile} / {book.project}
                </strong>
              </div>
              {onCloseBook && (
                <button
                  type="button"
                  className="calmSelfGhostBtn"
                  onClick={onCloseBook}
                >
                  Đổi sổ ở mục lục
                </button>
              )}
            </div>
          ) : (
            <div className="calmNotebookFormWrap">{formNode}</div>
          )}

          <div className="calmModalProgressWrap">
            <StudyProgress rows={rows} />
          </div>

          {rows.length > 0 && (
            <details className="calmModalHistory">
              <summary>Hồ sơ tự kiểm · {rows.length} bản lưu</summary>
              {rows
                .slice()
                .reverse()
                .map((r) => renderHistory(r))}
            </details>
          )}
        </div>
      </div>
    </div>
  );
}

export function SelfStudyDiagnosticModal({
  open,
  diagnoses,
  units,
  onClose,
}: {
  open: boolean;
  diagnoses: readonly (readonly [string, ...string[]])[];
  units: UnitCard[];
  onClose: () => void;
}) {
  if (!open) return null;
  return (
    <div
      className="calmSelfOverlay isCenter"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        className="calmSelfModal"
        role="dialog"
        aria-modal="true"
        aria-label="Kiểm tra trình độ"
      >
        <div className="calmModalHead">
          <div>
            <span className="calmDrawerEyebrow studioMono">
              CHỌN ĐIỂM BẮT ĐẦU
            </span>
            <h2>Kiểm tra trình độ</h2>
          </div>
          <button
            type="button"
            className="calmDrawerCloseBtn"
            aria-label="Đóng kiểm tra trình độ"
            onClick={onClose}
          >
            <X />
          </button>
        </div>

        <div className="calmModalBody">
          <p className="calmModalLead">
            Chọn đúng chỗ bạn đang vướng để vào thẳng bài phù hợp, không cần hoàn
            thành bài trước. Tự khai không cấp chứng nhận.
          </p>
          <div className="calmDiagList">
            {diagnoses.map(([task, ...ids], i) => (
              <div className="calmDiagRow" key={task}>
                <span className="calmDiagLevel studioMono">CẤP {i}</span>
                <p>{task}</p>
                <div className="calmDiagLinks">
                  {ids.map((k) => (
                    <Link
                      key={k}
                      to={root + "/" + k}
                      onClick={onClose}
                    >
                      {k} · {units.find((t) => t.id === k)?.goal}
                    </Link>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
