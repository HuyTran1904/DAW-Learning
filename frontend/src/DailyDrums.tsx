import { useLayoutEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { claimPlayback } from "./playbackFocus";
import { KitPicker } from "./KitPicker";
import { variants, kits } from "./drums10";
import { Deck, keys, pads } from "./deck";

const PAD_CODES = [
  "A1",
  "A2",
  "A3",
  "A4",
  "A5",
  "A6",
  "B1",
  "B2",
  "B3",
  "B4",
  "B5",
  "B6",
];

export function DailyDrums({
  deck,
  pause,
}: {
  deck: Deck;
  pause: () => void;
}) {
  const [kit, setKit] = useState(deck.kit);
  const [beat, run] = useState(false);
  const [tempo, bpm] = useState(deck.rate);
  const [swing, set] = useState(deck.swing);
  const frame = useRef(0);
  const tap = useRef(0);
  const root = useRef<HTMLDivElement>(null);

  function light() {
    cancelAnimationFrame(frame.current);
    const { mask, pending } = deck.padLights();
    root.current
      ?.querySelectorAll("button")
      .forEach((b, i) =>
        b.toggleAttribute("data-playing", !!(mask & (1 << i))),
      );
    if (pending) frame.current = requestAnimationFrame(light);
  }

  function rate(n: number) {
    deck.rate = Math.min(220, Math.max(40, n));
    bpm(deck.rate);
  }

  useLayoutEffect(() => {
    function press(e: KeyboardEvent) {
      if (document.querySelector("dialog[open]")) return;
      if (
        e.shiftKey ||
        e.ctrlKey ||
        e.altKey ||
        e.metaKey ||
        e.repeat ||
        (e.target as HTMLElement).matches(
          "input,textarea,select,[contenteditable]",
        )
      )
        return;
      const i = keys.indexOf(e.key.toLowerCase());
      if (e.key.length === 1 && i >= 0) {
        const button = root.current?.querySelectorAll("button")[i];
        button?.setAttribute("data-held", "");
        button?.click();
      }
    }
    function release(e: KeyboardEvent) {
      const i = keys.indexOf(e.key.toLowerCase());
      root.current?.querySelectorAll("button")[i]?.removeAttribute("data-held");
    }
    function reset() {
      cancelAnimationFrame(frame.current);
      root.current?.querySelectorAll("button").forEach((b) => {
        b.removeAttribute("data-playing");
        b.removeAttribute("data-held");
      });
      run(false);
    }
    window.addEventListener("keyup", release);
    window.addEventListener("keydown", press);
    window.addEventListener("deckstop", reset);
    return () => {
      cancelAnimationFrame(frame.current);
      window.removeEventListener("keyup", release);
      window.removeEventListener("keydown", press);
      window.removeEventListener("deckstop", reset);
    };
  }, []);

  return (
    <section className="drums studioCard studioCardRhythm">
      <div className="studioCardHead">
        <div className="studioCardTitleRow">
          <span className="domainPill rhythm" aria-hidden="true">
            RHYTHM
          </span>
          <h2>
            Hộp trống 12-Pad · Drum Matrix
            <KitPicker deck={deck} pause={pause} active={kit} apply={setKit} />
            <Link to="/studio">16 bước →</Link>
          </h2>
        </div>
      </div>

      <div className="strip drumControlRow">
        <label className="studioMetricBox">
          <span>BPM</span>
          <input
            aria-label="Tempo"
            type="number"
            min={40}
            max={220}
            key={tempo}
            defaultValue={tempo}
            onBlur={(e) => rate(+e.target.value || 100)}
            onKeyDown={(e) => {
              if (e.key === "Enter") e.currentTarget.blur();
            }}
          />
        </label>
        <label className="studioSwingSlider">
          <span className="studioMono">Swing {swing}%</span>
          <input
            type="range"
            className="studioFader amberFader"
            max={45}
            value={swing}
            style={{ "--fill": `${(swing / 45) * 100}%` } as React.CSSProperties}
            onChange={(e) => {
              deck.swing = +e.target.value;
              set(deck.swing);
            }}
          />
        </label>
        <button
          className="drumUtilBtn"
          onClick={() => {
            const now = performance.now();
            if (tap.current && now - tap.current < 1600)
              rate(Math.round(60000 / (now - tap.current)));
            tap.current = now;
          }}
        >
          Tap Tempo
        </button>
        <button
          className={"drumUtilBtn playBeatBtn" + (beat ? " active" : "")}
          aria-pressed={beat}
          onClick={() => {
            pause();
            claimPlayback(deck);
            try {
              if (beat) deck.silence();
              else deck.sequence();
              light();
              run(deck.beat !== undefined);
            } catch {
              deck.error("Kiểm tra thiết bị âm thanh rồi bấm phát lại.");
            }
          }}
        >
          {beat ? "Dừng nhịp" : "Phát nhịp"}
        </button>
      </div>

      <div className="drumAxisStrip" aria-hidden="true">
        {[...keys.slice(0, 6)].map((k, idx) => (
          <span key={k}>
            {k.toUpperCase()}/{keys[idx + 6].toUpperCase()}
          </span>
        ))}
      </div>

      <div ref={root} className="pads studioPadMatrix">
        {pads.map((n, i) => (
          <button
            key={n}
            aria-keyshortcuts={keys[i]}
            className={"studioPad" + (i < 2 || i === 6 ? " primaryHit" : "")}
            onClick={() => {
              pause();
              if (deck.beat !== undefined) deck.silence();
              run(false);
              claimPlayback(deck);
              deck.hit(i, undefined, deck.kit, true);
              light();
            }}
          >
            <strong className="padCode" aria-hidden="true">
              {PAD_CODES[i]} · {keys[i].toUpperCase()}
            </strong>
            <span className="padName">
              {i === 5 ? variants.accent[kits[kit][5]] : n}
            </span>
            <span className="padLedBar" aria-hidden="true" />
          </button>
        ))}
      </div>
    </section>
  );
}
