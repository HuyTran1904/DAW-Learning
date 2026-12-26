import { useRef, useState } from "react";
import { createPortal } from "react-dom";
import type { Deck } from "./deck";
import { kits, padNames, variants } from "./drums10";
import { claimPlayback } from "./playbackFocus";

export function KitPicker({
  deck,
  pause,
  apply,
  active,
}: {
  deck: Deck;
  pause: () => void;
  apply: (s: string) => void;
  active: string;
}) {
  const dialog = useRef<HTMLDialogElement>(null);

  const [name, set] = useState(active);
  const [level, volume] = useState(deck.velocity);
  const [kick, snare, clap, closed, open, accent] = kits[name];
  const labels = [
    variants.kick[kick],
    variants.snare[snare],
    variants.clap[clap],
    variants.hat[closed],
    variants.hat[open],
    variants.accent[accent],
  ];
  return (
    <>
      <button
        type="button"
        className="kit-trigger"
        onClick={() => {
          pause();
          deck.silence();
          window.dispatchEvent(new Event("deckstop"));
          set(active);
          volume(deck.velocity);
          dialog.current?.showModal();
        }}
      >
        Bộ · {active}
      </button>
      {createPortal(
        <dialog
          className="leave-study kit-dialog"
          ref={dialog}
          onClose={() => deck.silence()}
          aria-label="Chọn bộ trống"
        >
          <h3>Chọn bộ trống</h3>
          <p>
            Âm tổng hợp · Bấm từng tiếng để nghe thử. Thử Hat mở rồi Hat kín để
            nghe phần đuôi bị ngắt.
          </p>
          <label>
            Phong cách
            <select
              value={name}
              onChange={(e) => {
                deck.silence();
                set(e.target.value);
              }}
            >
              {Object.keys(kits).map((n) => (
                <option key={n}>{n}</option>
              ))}
            </select>
          </label>
          <label>
            Lực đánh {Math.round(level * 100)}%
            <input
              type="range"
              min={0.15}
              max={1}
              step={0.01}
              value={level}
              onChange={(e) => volume(Number(e.target.value))}
            />
          </label>
          <div className="kit-sounds">
            {padNames.map((p, i) => (
              <button
                type="button"
                key={p}
                onClick={() => {
                  claimPlayback(deck);
                  const old = deck.velocity;
                  deck.velocity = level;
                  deck.hit(i, undefined, name, true);
                  deck.velocity = old;
                }}
              >
                {p} <small>{labels[i]}</small>
              </button>
            ))}
          </div>
          <div>
            <button type="button" onClick={() => dialog.current?.close()}>
              Hủy
            </button>
            <button
              type="button"
              className="cta"
              onClick={() => {
                deck.kit = name;
                deck.velocity = level;
                apply(name);
                dialog.current?.close();
              }}
            >
              Dùng bộ này
            </button>
          </div>
        </dialog>,
        document.body,
      )}
    </>
  );
}
