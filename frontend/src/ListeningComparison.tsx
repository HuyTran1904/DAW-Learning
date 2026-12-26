import { useEffect, useMemo, useRef, useState, type ComponentProps } from "react";
import { CoachPlayer } from "./CoachPlayer";

type Sample = 0 | 1;

export function ListeningComparison({
  prompt, clips, onBlind, revealText, ...player
}: ComponentProps<typeof CoachPlayer> & { prompt: string; onBlind?: (hidden:boolean)=>void; revealText?: string }) {
  const [round, setRound] = useState(0);
  const [secret, setSecret] = useState<Sample | null>(null);
  const [picked, setPicked] = useState<Sample | null>(null);
  const [heard, setHeard] = useState<number[]>([]);
  const concealed = secret !== null;
  const panel = useRef<HTMLDivElement>(null);
  const retry = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (picked !== null) retry.current?.focus();
    else if (round > 0) panel.current?.querySelector<HTMLButtonElement>(".coachPlayer button")?.focus();
  }, [round, picked]);
  const samples = useMemo(() => {
    if (secret === null) return clips;
    return [clips[0], clips[1], clips[secret]].map((clip, i) => ({
      wav: clip.wav, name: ["Mẫu A", "Mẫu B", "Âm X"][i],
    }));
  }, [clips, secret]);

  function changeMode(test: boolean) {
    window.dispatchEvent(new Event("stopcoach"));
    onBlind?.(test);
    player.say("");
    setRound((n) => n + 1);
    setSecret(test ? (Math.random() < .5 ? 0 : 1) : null);
    setPicked(null);
    setHeard([]);
  }

  const labels = ["A", "B", "X"];
  const remaining = labels.filter((_, i) => !heard.includes(i));
  return (
    <div className="listeningComparison atelierBlindAbCard" ref={panel}>
      <div className="tools atelierBlindCardHead">
        <strong className="blindCardTitle">
          {concealed ? "Âm X giống mẫu nào?" : "Kiểm tra nghe mù · A/B"}
        </strong>
        <button
          type="button"
          className={"atelierBlindToggleBtn" + (concealed ? " isBlindOn" : "")}
          onClick={() => changeMode(!concealed)}
        >
          {concealed ? "Về nghe có hướng dẫn" : "Thử nghe giấu đáp án"}
          <span className="blindSwitchTrack" aria-hidden="true">
            <span className="blindSwitchKnob" />
          </span>
        </button>
      </div>
      {concealed ? (
        <>
          <p className="blindSubHint">
            Nghe A và B, rồi so với X. Có thể đổi mẫu giữa chừng. Các mẫu đã cân mức âm trung bình (RMS).
          </p>
          <div className="blindCurtainBanner" aria-hidden="true">
            {labels.map((lbl, idx) => (
              <div
                key={lbl}
                className={
                  "blindOrb" + (heard.includes(idx) ? " heard" : "")
                }
              >
                <span>{lbl}</span>
                <small>{heard.includes(idx) ? "Đã nghe" : "🔒 Ẩn"}</small>
              </div>
            ))}
          </div>
        </>
      ) : (
        <p className="beatPrompt">{prompt}</p>
      )}
      <CoachPlayer
        key={round}
        {...player}
        clips={samples}
        blind={concealed}
        onHeard={concealed ? (index) => setHeard((seen) =>
          seen.includes(index) ? seen : [...seen, index],
        ) : undefined}
      />
      {secret !== null && (
        <div className="listeningChoice">
          <div className="tools">
            {([0, 1] as const).map((i) => (
              <button
                key={i}
                type="button"
                disabled={remaining.length > 0 || picked !== null}
                aria-pressed={picked === i}
                onClick={() => setPicked(i)}
              >
                X giống {labels[i]}
              </button>
            ))}
            {picked !== null && <button type="button" ref={retry} onClick={() => changeMode(true)}>Thử lượt khác</button>}
          </div>
          <div role="status">
            {picked === null ? (
              remaining.length ? "Cần nghe thêm " + remaining.join(", ") : "Đã phát đủ ba mẫu. Chọn A hoặc B."
            ) : (
              <>
                <strong>{picked === secret ? "Đúng rồi." : "Thử nghe lại nhé."} X là {clips[secret].name}.</strong>
                <p>{prompt}</p>
                {revealText && <p>{revealText}</p>}
                <p>Nghe lại hai mẫu để kiểm tra. {clips[0].name} · {clips[1].name}.</p>
                <small>Lượt này chỉ để luyện nghe, không cộng điểm kỹ năng.</small>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
