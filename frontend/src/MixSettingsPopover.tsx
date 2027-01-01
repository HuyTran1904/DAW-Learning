import { useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import { Settings, X } from "lucide-react";
import { inCheck } from "./ClapCheck";
import {
  CoachEngineBar,
  type InferenceDevice,
  type OllamaModel,
} from "./CoachEngineBar";
import type { Prefs } from "./CoachMemory";
import type { CoachQuestion } from "./models";

interface MixSettingsPopoverProps {
  open: boolean;
  onToggle: () => void;
  onClose: () => void;
  cloud: boolean;
  cloudModel?: string;
  cloudEstimate?: number | string;
  teacher: boolean;
  blind: boolean;
  local: boolean;
  rerank: boolean;
  model: OllamaModel;
  device: InferenceDevice;
  daw: NonNullable<CoachQuestion["daw"]>;
  prefs: Prefs;
  genre: string;
  onToggleLocal: (v: boolean) => void;
  onToggleRerank: (v: boolean) => void;
  onChangeModel: (m: OllamaModel) => void;
  onChangeDevice: (d: InferenceDevice) => void;
  onApplyPreset40: () => void;
  onChangeDaw: (val: string) => void;
  onEditCustomDaw: (editing: boolean) => void;
  onChangePrefs: (next: Prefs) => void;
  onChangeGenre: (g: string) => void;
  onToggleTeacher: () => void;
}

export function MixSettingsPopover({
  open,
  onToggle,
  onClose,
  cloud,
  cloudModel,
  cloudEstimate,
  teacher,
  blind,
  local,
  rerank,
  model,
  device,
  daw,
  prefs,
  genre,
  onToggleLocal,
  onToggleRerank,
  onChangeModel,
  onChangeDevice,
  onApplyPreset40,
  onChangeDaw,
  onEditCustomDaw,
  onChangePrefs,
  onChangeGenre,
  onToggleTeacher,
}: MixSettingsPopoverProps) {
  const wrapRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => {
      if (!wrapRef.current?.contains(e.target as Node)) onClose();
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        onClose();
      }
    };
    window.addEventListener("mousedown", onDown);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("mousedown", onDown);
      window.removeEventListener("keydown", onKey);
    };
  }, [open, onClose]);

  return (
    <div className="mxSettingsWrap" ref={wrapRef}>
      <button
        type="button"
        className={`mxIconBtn${open ? " isOpen" : ""}`}
        aria-label="Cài đặt AI & kỹ thuật"
        aria-expanded={open}
        aria-haspopup="dialog"
        title="Cài đặt Ollama, MiniLM, model AI & DAW"
        onClick={onToggle}
      >
        <Settings />
      </button>

      {/* Kept mounted (height: 0 when closed) to keep E2E DOM hooks intact while hiding clutter */}
      <div
        className={`mxSettingsPopover${open ? " isOpen" : ""}`}
        role="dialog"
        aria-label="Cài đặt kỹ thuật AI MixCoach"
        aria-hidden={!open}
      >
        <div className="mxSettingsHead">
          <strong>Cài đặt AI &amp; Kỹ thuật</strong>
          <button
            type="button"
            className="mxPopCloseBtn"
            aria-label="Đóng cài đặt"
            tabIndex={open ? 0 : -1}
            onClick={onClose}
          >
            <X />
          </button>
        </div>

        <div className="mxSettingsBody">
          <CoachEngineBar
            teacher={teacher}
            local={local}
            rerank={rerank}
            model={model}
            device={device}
            onToggleLocal={onToggleLocal}
            onToggleRerank={onToggleRerank}
            onChangeModel={onChangeModel}
            onChangeDevice={onChangeDevice}
            onApplyPreset40={onApplyPreset40}
          />

          <div className="mxSettingsSection">
            <span className="mxSettingsEyebrow studioMono">
              CLOUD &amp; CHI PHÍ ƯỚC TÍNH
            </span>
            <p className="mxCloudMeta">
              {cloud ? (
                <>
                  Đang dùng <strong className="studioMono">{cloudModel || "gemini-helium"}</strong>{" "}
                  · ước tính{" "}
                  <strong className="studioMono">
                    ~{cloudEstimate ?? "0.0306"} USD/lượt
                  </strong>
                  .{" "}
                  <Link to="/profile" onClick={onClose}>
                    Cài đặt →
                  </Link>
                </>
              ) : (
                <>
                  Chế độ cục bộ / ngoại tuyến (0 USD).{" "}
                  <Link to="/profile" onClick={onClose}>
                    Cấu hình Cloud AI →
                  </Link>
                </>
              )}
            </p>
            {!blind && !inCheck() && (
              <button
                type="button"
                className={`mxBtnQuiet mxFullBtn${teacher ? " isActive" : ""}`}
                aria-pressed={teacher}
                onClick={onToggleTeacher}
              >
                Gemini · gia sư {teacher ? "(Đang bật)" : "(Tắt)"}
              </button>
            )}
          </div>

          <div className="mxSettingsSection">
            <span className="mxSettingsEyebrow studioMono">
              NGỮ CẢNH PHÒNG THU
            </span>
            <div className="mxSettingsGrid2">
              <label className="mxField">
                <span>DAW chính</span>
                <select value={daw} onChange={(e) => onChangeDaw(e.target.value)}>
                  <option>FL Studio</option>
                  <option>Ableton Live</option>
                  <option>Audacity</option>
                  <option value="other">Phần mềm khác</option>
                </select>
              </label>

              <label className="mxField">
                <span>Cách giải thích</span>
                <select
                  value={prefs.level}
                  onChange={(e) =>
                    onChangePrefs({
                      ...prefs,
                      level: e.target.value as Prefs["level"],
                    })
                  }
                >
                  <option value="new">Mới học</option>
                  <option value="basic">Đã biết cơ bản</option>
                  <option value="deep">Đi sâu</option>
                </select>
              </label>
            </div>

            {daw === "other" && (
              <label className="mxField">
                <span>Tên DAW</span>
                <input
                  maxLength={120}
                  value={prefs.daw === "other" ? "" : prefs.daw}
                  placeholder="Tên trên hồ sơ"
                  onFocus={() => onEditCustomDaw(true)}
                  onBlur={() => onEditCustomDaw(false)}
                  onChange={(e) =>
                    onChangePrefs({ ...prefs, daw: e.target.value || "other" })
                  }
                />
              </label>
            )}

            <label className="mxField">
              <span>Mục tiêu buổi học</span>
              <input
                maxLength={120}
                value={prefs.goal}
                placeholder="VD: Giữ bass rõ ở loa mono"
                onChange={(e) =>
                  onChangePrefs({ ...prefs, goal: e.target.value })
                }
              />
            </label>

            <label className="mxField">
              <span>Thể loại (tùy chọn)</span>
              <input
                maxLength={60}
                value={genre}
                placeholder={prefs.genre || "Trap / Pop R&B"}
                onChange={(e) => onChangeGenre(e.target.value)}
              />
            </label>
          </div>
        </div>
      </div>
    </div>
  );
}
