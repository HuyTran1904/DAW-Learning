import { Link } from "react-router-dom";
import { ArrowLeft } from "lucide-react";

const STEPS = ["Nghe mẫu", "Tự làm", "So sánh", "Sửa", "Kết quả"] as const;

interface ClapHeaderBarProps {
  currentStep: number;
  bpm: number;
  earCheck: boolean;
  onToggleEarCheck: () => void;
}

export function ClapHeaderBar({
  currentStep,
  bpm,
  earCheck,
  onToggleEarCheck,
}: ClapHeaderBarProps) {
  return (
    <header className="clpHeaderBar" aria-label="Thanh tiêu đề bài học Căn nhịp tiếng vỗ tay">
      <div className="clpHeaderLeft">
        <Link className="clpBackPill" to="/today">
          <ArrowLeft aria-hidden="true" />
          <span>Hôm nay</span>
        </Link>

        <h1 className="clpHeaderTitle">Căn nhịp tiếng vỗ tay</h1>

        <nav className="clpStepper" aria-label="5 bước thực hành">
          {STEPS.map((name, i) => {
            const isActive = i === currentStep;
            const isDone = i < currentStep;
            return (
              <span
                key={name}
                aria-current={isActive ? "step" : undefined}
                className={
                  "clpStepPill" +
                  (isActive ? " isActive" : isDone ? " isDone" : "")
                }
              >
                {i + 1}. {name}
              </span>
            );
          })}
        </nav>
      </div>

      <div className="clpHeaderRight">
        <div className="clpEarToggleWrap">
          <button
            type="button"
            role="switch"
            aria-checked={earCheck}
            aria-label="Tự kiểm bằng tai"
            className={`clpSwitch${earCheck ? " isOn" : ""}`}
            title="Ẩn gợi ý thị giác để tự kiểm tra bằng tai [E]"
            onClick={onToggleEarCheck}
          >
            <span className="clpSwitchThumb" aria-hidden="true" />
          </button>
          <span className="clpEarToggleLbl" onClick={onToggleEarCheck}>
            Tự kiểm bằng tai
          </span>
        </div>

        <span className="clpBpmChip studioMono">
          {bpm} BPM · 4/4
        </span>
      </div>
    </header>
  );
}
