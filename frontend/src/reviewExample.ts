// Only a bounded exercise key may travel back from a local backup.
// The server resolves the current chapter and rebuilds both clips on demand.
const minorKeys: Record<string, string> = {
  ab: "La giáng", eb: "Mi giáng", bb: "Si giáng", f: "Fa", c: "Đô",
  g: "Sol", d: "Rê", a: "La", e: "Mi", b: "Si", fs: "Fa thăng",
  cs: "Đô thăng", gs: "Sol thăng", ds: "Rê thăng", as: "La thăng",
};

function note(key: string) {
  return key[0].toUpperCase() + key.slice(1).replace("s", "♯").replace("b", "♭");
}

export function savedNinth(chapter: string, key: unknown): string | undefined {
  if (typeof key !== "string" || key.length > 20 ||
      !["ref-mt-howtowritejazzchords", "ref-mt-jazzchordbasics"].includes(chapter)) return;
  return /^ref-ninth-([A-G][♯♭]?(?:maj|m)?9)$/.exec(key)?.[1];
}

export function examplePrompt(chapter: string, key: unknown): string | undefined {
  if (typeof key !== "string" || key.length > 48) return;
  const chord = savedNinth(chapter, key);
  if (chord) return "Xếp năm nốt của " + chord + " từ thấp lên cao. Nốt nào được thêm vào so với " + chord.slice(0, -1) + "7?";
  const minor = /^ref-minor-([a-g][bs]?)$/.exec(key);
  if (minor && chapter === "ref-mt-diatonicchordsinminor" && minorKeys[minor[1]])
    return "Trong giọng " + minorKeys[minor[1]] + " thứ, đổi một nốt nào để hợp âm bậc năm từ thứ thành trưởng?";
  const pair = /^ref-beats-([1-9][0-9]{2,4})-([1-9][0-9]{2,4})$/.exec(key);
  if (pair && chapter === "ref-unsw-beats") {
    const low = Number(pair[1]), high = Number(pair[2]);
    if (low >= 800 && high <= 16000 && high - low >= 5 && high - low <= 100) {
      const hz = (n: number) => (n / 10).toLocaleString("vi-VN", { useGrouping: false }) + " Hz";
      return "Khi phát cùng lúc " + hz(low) + " và " + hz(high) + ", bạn dự đoán nghe mấy nhịp phồng mỗi giây?";
    }
  }
  const line = /^ref-line-([a-g][bs]?)-([a-g][bs]?)-([a-g][bs]?)$/.exec(key);
  if (line && chapter === (line[1] === line[3] ? "ref-mt-neighbortones" : "ref-mt-passingtones"))
    return "Hát thử " + line.slice(1).map(note).join(" – ") + ". Sau nốt giữa, giai điệu đi tiếp hay trở về?";
  const pitch = /^ref-pitch-([ud])-([a-g][bs]?)-([a-g][bs]?)(?:-([a-g][bs]?))?$/.exec(key);
  if (pitch) {
    if (pitch[4] && chapter === "ref-mt-triadsintroduction")
      return "Ba nốt " + pitch.slice(2).map(note).join(" – ") + " tạo thành hợp âm gì?";
    if (!pitch[4] && ["ref-mt-intervalsintroduction", "ref-mt-augmentedanddiminishedintervals"].includes(chapter))
      return "Từ " + note(pitch[2]) + (pitch[1] === "u" ? " lên " : " xuống ") + note(pitch[3]) + " là quãng gì?";
  }
  if (chapter === "ref-mt-invertedtriads" && /^ref-bass-[a-g][bs]?m?z[a-g][bs]?(?:-[a-g][bs]?m?z[a-g][bs]?)?$/.test(key)) {
    const chords = key.slice(9).split("-").map(chord => chord.split("z").map(note).join("/"));
    return "Với " + chords.join(" và ") + ", nốt nào nằm ở bè trầm? Thử so với thế gốc.";
  }
}
