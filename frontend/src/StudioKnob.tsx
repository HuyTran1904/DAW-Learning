import { useEffect, useRef, useState } from "react";

interface StudioKnobProps {
  label: string;
  value: number;
  min: number;
  max: number;
  defaultValue?: number;
  step?: number;
  unit?: string;
  accent?: string;
  size?: "sm" | "md";
  bipolar?: boolean;
  formatValue?: (v: number) => string;
  onChange: (next: number) => void;
}

export function StudioKnob({
  label,
  value,
  min,
  max,
  defaultValue,
  step = 1,
  unit = "",
  accent = "#E5C17A",
  size = "md",
  bipolar = false,
  formatValue,
  onChange,
}: StudioKnobProps) {
  const [dragging, setDragging] = useState(false);
  const dialRef = useRef<HTMLButtonElement>(null);
  const startY = useRef(0);
  const startVal = useRef(value);
  const latestRef = useRef({ value, min, max, step, onChange });
  latestRef.current = { value, min, max, step, onChange };

  useEffect(() => {
    const el = dialRef.current;
    if (!el) return;
    const handleWheel = (e: WheelEvent) => {
      e.preventDefault();
      const { value: v, min: lo, max: hi, step: st, onChange: emit } = latestRef.current;
      const dir = e.deltaY < 0 ? 1 : -1;
      const delta = dir * (e.shiftKey ? st * 0.2 : st);
      const clamped = Math.max(lo, Math.min(hi, v + delta));
      const eff = e.shiftKey ? Math.min(st, st / 5) : st;
      emit(Number((Math.round(clamped / eff) * eff).toFixed(2)));
    };
    el.addEventListener("wheel", handleWheel, { passive: false });
    return () => el.removeEventListener("wheel", handleWheel);
  }, []);
  const fallbackReset =
    defaultValue !== undefined ? defaultValue : (min + max) / 2;

  const ratio = Math.max(0, Math.min(1, (value - min) / (max - min || 1)));
  const angle = -135 + ratio * 270;
  const dim = size === "sm" ? 32 : 38;
  const r = size === "sm" ? 13 : 15.5;
  const cx = dim / 2;
  const cy = dim / 2;
  const circ = 2 * Math.PI * r;
  const arcLen = circ * (270 / 360);

  let dashOffset = arcLen * (1 - ratio);
  let arcRotate = 135;
  let activeLen = arcLen * ratio;
  if (bipolar) {
    const mid = 0.5;
    const delta = ratio - mid;
    activeLen = Math.abs(delta) * arcLen;
    dashOffset = arcLen - activeLen;
    arcRotate = delta >= 0 ? 270 : 270 - Math.abs(delta) * 270;
  }

  function clampStep(raw: number, fine = false) {
    const clamped = Math.max(min, Math.min(max, raw));
    const effectiveStep = fine ? Math.min(step, step / 5) : step;
    const snapped = Math.round(clamped / effectiveStep) * effectiveStep;
    return Number(snapped.toFixed(2));
  }

  function onPointerDown(e: React.PointerEvent<HTMLButtonElement>) {
    e.preventDefault();
    if (e.altKey) {
      onChange(fallbackReset);
      return;
    }
    setDragging(true);
    startY.current = e.clientY;
    startVal.current = value;

    const prevCursor = document.body.style.cursor;
    const prevSelect = document.body.style.userSelect;
    document.body.style.cursor = "ns-resize";
    document.body.style.userSelect = "none";

    const handleMove = (ev: PointerEvent) => {
      const dy = startY.current - ev.clientY;
      // Shift + Drag = 1/5 sensitivity fine-tune
      const sensitivity = ev.shiftKey ? 600 : 120;
      const delta = (dy / sensitivity) * (max - min);
      onChange(clampStep(startVal.current + delta, ev.shiftKey));
    };
    const handleUp = () => {
      setDragging(false);
      document.body.style.cursor = prevCursor;
      document.body.style.userSelect = prevSelect;
      window.removeEventListener("pointermove", handleMove);
      window.removeEventListener("pointerup", handleUp);
    };
    window.addEventListener("pointermove", handleMove);
    window.addEventListener("pointerup", handleUp);
  }

  function onKeyDown(e: React.KeyboardEvent<HTMLButtonElement>) {
    const mult = e.shiftKey ? 0.2 : 1;
    if (e.key === "ArrowUp" || e.key === "ArrowRight") {
      e.preventDefault();
      onChange(clampStep(value + step * mult, e.shiftKey));
    } else if (e.key === "ArrowDown" || e.key === "ArrowLeft") {
      e.preventDefault();
      onChange(clampStep(value - step * mult, e.shiftKey));
    } else if (e.key === "Home") {
      e.preventDefault();
      onChange(min);
    } else if (e.key === "End") {
      e.preventDefault();
      onChange(max);
    }
  }

  const display = formatValue
    ? formatValue(value)
    : `${bipolar && value > 0 ? "+" : ""}${Number.isInteger(value) ? value : value.toFixed(1)}${unit}`;

  return (
    <div className={`stKnobWrap ${size}${dragging ? " isDragging" : ""}`}>
      {dragging && (
        <span className="stDragTooltip studioMono" role="tooltip">
          {display}
        </span>
      )}
      <button
        ref={dialRef}
        type="button"
        className="stKnobDial"
        style={{ width: dim, height: dim }}
        role="slider"
        aria-label={label}
        aria-valuemin={min}
        aria-valuemax={max}
        aria-valuenow={value}
        aria-valuetext={display}
        title={`${label}: ${display} (Kéo dọc · Shift tinh chỉnh 1/5 · Nháy đúp / Alt+Click đặt lại)`}
        onPointerDown={onPointerDown}
        onDoubleClick={() => onChange(fallbackReset)}
        onKeyDown={onKeyDown}
      >
        <svg viewBox={`0 0 ${dim} ${dim}`} aria-hidden="true">
          <circle
            cx={cx}
            cy={cy}
            r={r}
            fill="none"
            stroke="rgba(255,255,255,0.09)"
            strokeWidth="2.2"
            strokeDasharray={`${arcLen} ${circ}`}
            strokeLinecap="round"
            transform={`rotate(135 ${cx} ${cy})`}
          />
          {activeLen > 0.5 && (
            <circle
              cx={cx}
              cy={cy}
              r={r}
              fill="none"
              stroke={accent}
              strokeWidth="2.3"
              strokeDasharray={`${activeLen} ${circ}`}
              strokeDashoffset={bipolar ? 0 : dashOffset - (arcLen - activeLen)}
              strokeLinecap="round"
              transform={`rotate(${arcRotate} ${cx} ${cy})`}
            />
          )}
        </svg>
        <span
          className="stKnobCap"
          style={{ transform: `rotate(${angle}deg)` }}
        >
          <i className="stKnobNotch" style={{ background: accent }} />
        </span>
      </button>
      <span className="stKnobLabel">{label}</span>
      <span className="stKnobVal studioMono">{display}</span>
    </div>
  );
}
