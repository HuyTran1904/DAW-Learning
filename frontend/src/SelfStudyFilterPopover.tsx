import { useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import { ChevronDown } from "lucide-react";
import { starts, choose } from "./studyDecision";
import { root } from "./studyLabels";
import { styleBriefs } from "./styleBriefs";
import type { Notebook } from "./models";

export function SelfStudyFilterPopover({
  open,
  onToggle,
  onClose,
  activeCount,
  style,
  kit,
  time,
  dueOnly,
  onStyleChange,
  onKitChange,
  onTimeChange,
  onDueOnlyChange,
  onClearAll,
  resume,
}: {
  open: boolean;
  onToggle: () => void;
  onClose: () => void;
  activeCount: number;
  style: string;
  kit: string;
  time: number;
  dueOnly: boolean;
  onStyleChange: (val: string) => void;
  onKitChange: (val: string) => void;
  onTimeChange: (val: string) => void;
  onDueOnlyChange: (val: boolean) => void;
  onClearAll: () => void;
  resume?: { resumeStudy: boolean; book?: Notebook; fromWork?: string };
}) {
  const wrapRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    function onPointerDown(e: MouseEvent) {
      if (wrapRef.current && !wrapRef.current.contains(e.target as Node)) {
        onClose();
      }
    }
    document.addEventListener("mousedown", onPointerDown);
    return () => document.removeEventListener("mousedown", onPointerDown);
  }, [open, onClose]);

  return (
    <div className="calmFilterPopoverWrap" ref={wrapRef}>
      <button
        type="button"
        className={
          "calmSelfFilterTrigger" +
          (open ? " isOpen" : "") +
          (activeCount > 0 ? " hasActive" : "")
        }
        aria-expanded={open}
        aria-haspopup="dialog"
        onClick={onToggle}
      >
        <span>Mục tiêu &amp; Bộ lọc</span>
        {activeCount > 0 && (
          <span className="calmFilterBadge studioMono">{activeCount}</span>
        )}
        <ChevronDown className="calmFilterChevron" aria-hidden="true" />
      </button>

      {open && (
        <div
          className="calmFilterPopover"
          role="dialog"
          aria-label="Mục tiêu và bộ lọc tự học"
        >
          <div className="calmPopoverSection">
            <span className="calmPopoverEyebrow">MỤC TIÊU NHANH</span>
            <div className="calmGoalLinksList">
              <Link to="/learn/try" onClick={onClose}>
                <strong>Thử làm nhạc ngay</strong>
                <small>4 ô nhịp trực tiếp trên trình duyệt</small>
              </Link>
              <Link to="/learn/demo" onClick={onClose}>
                <strong>Tạo demo 60–90 giây</strong>
                <small>Từ vòng lặp tới đoạn có bố cục rõ</small>
              </Link>
              <Link to="/learn/brief" onClick={onClose}>
                <strong>Phối cho ca sĩ · Mô phỏng</strong>
                <small>Thực hành theo yêu cầu bài hát mẫu</small>
              </Link>
            </div>
          </div>

          <div className="calmPopoverDivider" />

          <div className="calmPopoverSection">
            <span className="calmPopoverEyebrow">BỘ LỌC GIÁO TRÌNH</span>
            <div className="calmPopoverFields">
              <label className="calmPopoverField">
                <span>
                  Phong cách
                  <span className="srOnly">
                    {" "}
                    · Thể loại · đổi lời đề của 3 bài
                  </span>
                </span>
                <select
                  aria-label="Thể loại · đổi lời đề của 3 bài"
                  value={style}
                  onChange={(e) => onStyleChange(e.target.value)}
                >
                  <option value="">Mọi phong cách</option>
                  {styleBriefs.map(([name]) => (
                    <option key={name}>{name}</option>
                  ))}
                </select>
              </label>

              <label className="calmPopoverField">
                <span>
                  Thiết bị
                  <span className="srOnly"> và điều kiện</span>
                </span>
                <select
                  aria-label="Thiết bị và điều kiện"
                  value={kit}
                  onChange={(e) => onKitChange(e.target.value)}
                >
                  <option value="">Tất cả thiết bị</option>
                  <option value="basic">Bộ cơ bản</option>
                  {["Phím đàn", "Mic", "giọng", "Hệ nghe", "cộng tác"].map(
                    (s) => (
                      <option key={s}>{s}</option>
                    ),
                  )}
                </select>
              </label>

              <label className="calmPopoverField">
                <span>
                  Thời lượng
                  <span className="srOnly">
                    {" "}
                    · Thời gian tối đa · tổng đọc, tập và tự làm
                  </span>
                </span>
                <select
                  aria-label="Thời gian tối đa · tổng đọc, tập và tự làm"
                  value={time}
                  onChange={(e) => onTimeChange(e.target.value)}
                >
                  <option value={0}>Không giới hạn</option>
                  {[15, 25, 45, 90, 180].map((n) => (
                    <option key={n} value={n}>
                      ≤ {n} phút
                    </option>
                  ))}
                </select>
              </label>

              <label className="calmPopoverCheckbox">
                <input
                  type="checkbox"
                  checked={dueOnly}
                  onChange={(e) => onDueOnlyChange(e.target.checked)}
                />
                <span>Chỉ hiện cần ôn</span>
              </label>
            </div>
          </div>

          <div className="calmPopoverDivider" />

          <div className="calmPopoverSection">
            <span className="calmPopoverEyebrow">ĐIỂM BẮT ĐẦU KHÁC</span>
            <div className="calmStartChips">
              <Link to={root + "/P02.06"} onClick={onClose}>
                Tôi đã biết làm beat
              </Link>
              <Link to="/learn/foundation" onClick={onClose}>
                Buổi đầu · Luyện nền tảng
              </Link>
              {Object.entries(starts).map(([label, id]) => (
                <Link
                  key={id}
                  state={resume}
                  onClick={() => {
                    choose(label);
                    onClose();
                  }}
                  to={id.startsWith("/") ? id : root + "/" + id}
                >
                  {label}
                </Link>
              ))}
            </div>
          </div>

          {activeCount > 0 && (
            <div className="calmPopoverFoot">
              <button
                type="button"
                className="calmSelfGhostBtn"
                onClick={onClearAll}
              >
                Xóa mọi bộ lọc
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
