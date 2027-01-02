import { useEffect, useRef } from "react";
import { ChevronDown, Download, Upload } from "lucide-react";

interface TriadMidiPopoverProps {
  open: boolean;
  onToggle: () => void;
  onClose: () => void;
  onExportMidi: () => void;
  onImportMidi: (file: File) => void;
}

export function TriadMidiPopover({
  open,
  onToggle,
  onClose,
  onExportMidi,
  onImportMidi,
}: TriadMidiPopoverProps) {
  const wrapRef = useRef<HTMLDivElement>(null);
  const fileRef = useRef<HTMLInputElement>(null);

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
    <div className="trdMidiPopWrap" ref={wrapRef}>
      {/* Hidden native input (ZERO Choose File exposed in UI) */}
      <input
        ref={fileRef}
        className="srOnlyField"
        type="file"
        accept=".mid,.midi"
        aria-label="Nhập tệp MIDI"
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) {
            onImportMidi(f);
            onClose();
          }
          e.target.value = "";
        }}
      />

      <button
        type="button"
        className={`trdQuietBtn trdMidiTrigger${open ? " isActive" : ""}`}
        aria-expanded={open}
        aria-haspopup="menu"
        onClick={onToggle}
      >
        <span className="studioMono">MIDI</span>
        <ChevronDown className="trdMidiChevron" aria-hidden="true" />
      </button>

      {open && (
        <div
          className="trdMidiPopover"
          role="menu"
          aria-label="Xuất và nhập tệp MIDI"
        >
          <span className="trdMidiPopEyebrow studioMono">TỆP MIDI (.MID)</span>
          <button
            type="button"
            role="menuitem"
            className="trdMidiActionBtn"
            onClick={() => {
              onExportMidi();
              onClose();
            }}
          >
            <Download aria-hidden="true" />
            <span>Xuất MIDI</span>
          </button>

          <button
            type="button"
            role="menuitem"
            className="trdMidiDropBtn"
            onClick={() => fileRef.current?.click()}
          >
            <Upload aria-hidden="true" />
            <span>Nhập MIDI từ máy</span>
          </button>
        </div>
      )}
    </div>
  );
}
