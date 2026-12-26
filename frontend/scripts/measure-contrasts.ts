/** Audit in memory using the exact lesson export functions. */
import { contrasts, renderContrast, contrastScore } from "../src/contrasts10";
import { midi10 } from "../src/arrange10";
import { wave24 } from "../src/pcm10";
import { matchGain } from "../src/comparison10";

for (const [id, c] of Object.entries(contrasts)) {
  const pair = renderContrast(c);
  const gain = c.preserve ? [1, 1] : matchGain(...pair);
  for (const [i, row] of [c.a, c.b].entries()) {
    const score = contrastScore(c, row);
    const wav = wave24(pair[i].channels, pair[i].rate);
    process.stdout.write(
      JSON.stringify({
        id,
        variant: "AB"[i],
        score,
        gain: gain[i],
        preserve: c.preserve,
        ask: c.ask,
        reason: c.reason,
        wav: Buffer.from(wav).toString("base64"),
        midi: Buffer.from(midi10(score)).toString("base64"),
      }) + "\n",
    );
  }
}
