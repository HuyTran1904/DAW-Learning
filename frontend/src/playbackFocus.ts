/** One playback owner per tab. Related voices share an owner. */
export function claimPlayback(owner: object) {
  document.querySelectorAll("audio").forEach((a) => {
    if (a !== owner && !a.paused) a.pause();
  });
  window.dispatchEvent(new CustomEvent("daw-play", { detail: owner }));
  if (!(owner instanceof HTMLMediaElement))
    window.dispatchEvent(new Event("stopcoach"));
}
export function observePlayback(owner: object, stop: () => void) {
  const interrupt = (event: Event) => {
    if ((event as CustomEvent).detail !== owner) stop();
  };
  window.addEventListener("daw-play", interrupt);
  return () => window.removeEventListener("daw-play", interrupt);
}
export function trackMedia() {
  document.addEventListener(
    "play",
    (event) => {
      const player = event.target;
      if (player instanceof HTMLAudioElement && !player.paused)
        claimPlayback(player);
    },
    true,
  );
}
