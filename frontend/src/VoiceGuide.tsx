import type { VoiceScore } from "./models";

export function VoiceGuide({
  score, current, onSeek,
}: {
  score: VoiceScore;
  current: number;
  onSeek: (step: number) => void;
}) {
  return (
    <div className="beatSteps voiceSteps" role="group" aria-label="Nốt của từng bè">
      {score.melody.map((note, i) => (
        <button
          key={i}
          type="button"
          aria-current={current === i ? "step" : undefined}
          aria-label={`Cột ${i + 1}, giai điệu ${note}, bè nền ${score.base[i]}`}
          onClick={() => onSeek(i)}
        >
          <span>{i + 1}</span>
          <span className="beatAccent">{note}</span>
          <span className="beatLow">{score.base[i]}</span>
        </button>
      ))}
    </div>
  );
}
