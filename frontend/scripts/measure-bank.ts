/** Run from tools.bank10. Render only isolated presets, with no learner inputs. */
import { comparison, type Clip, type Demo } from "../src/comparison10";
import { kits, padNames } from "../src/drums10";
import { keyboards, basses } from "../src/voices10";
import { patches } from "../src/synth10";

function emit(id: string, { rate, channels }: Clip) {
  console.log(
    JSON.stringify({
      id,
      rate,
      pcm: channels.map((ch) =>
        Buffer.from(ch.buffer, ch.byteOffset, ch.byteLength).toString("base64"),
      ),
    }),
  );
}
function compare(group: Demo["group"], names: string[], kit = "Pop") {
  for (const [index, name] of names.entries()) {
    const [a, b] = comparison({
      group,
      name,
      kit,
      pitch: group === "Bass" ? 36 : 60,
      velocity: 100,
      pedal: false,
      glide: 0,
      enhance: false,
      patch: patches[name] ?? patches.Lead,
    });
    if (group === "Trống" && kit === "Pop") emit("9.1/Trống/" + name, a);
    if (index === 0 && (group === "Phím" || group === "Bass"))
      emit("9.1/" + group, a);
    const prefix = group === "Trống" ? group + "/" + kit : group;
    emit("10.0/" + prefix + "/" + name, b);
  }
}
for (const kit of Object.keys(kits)) compare("Trống", padNames, kit);
compare("Phím", Object.keys(keyboards));
compare("Bass", Object.keys(basses));
compare("Synth", Object.keys(patches));
