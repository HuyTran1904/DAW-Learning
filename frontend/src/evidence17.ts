import { checkDelivery } from "./handoff";
import type { WorkData, WaveProof } from "./models";
import { answers, present, withFields, type Fields, type Kind } from "./work16";

export type Slot = WaveProof["slot"];
export function seconds(value?: string) {
  const m = /^([0-9]{1,3}):([0-5][0-9])$/.exec(value?.trim() ?? "");
  return m ? Number(m[1]) * 60 + Number(m[2]) : -1;
}
export function valid(value?: string, limit = Infinity) {
  const t = seconds(value);
  return t >= 0 && t < limit;
}
export function pair(v: Fields, revision: boolean): Slot[] {
  return revision ? [v.take === "Giữ B" ? "B" : "A", "C"] : ["A", "B"];
}
export function markers(v: Fields, isC: boolean, kind: Kind) {
  const first = isC ? v.changed : kind === "brief" ? v.region : v.marker;
  return [
    [first, v[isC ? "offsetC" : "offsetB"]?.trim() || first],
    ...(isC ? [[v.control, v.offsetControl?.trim() || v.control]] : []),
  ];
}
export function inRange(
  v: Fields,
  waves: WaveProof[],
  isC: boolean,
  kind: Kind,
) {
  const points = markers(v, isC, kind);
  return pair(v, isC).every((slot, i) => {
    const limit = Math.min(
      kind === "brief" || kind === "demo" ? 90 : Infinity,
      waves.find((w) => w.slot === slot)?.seconds ?? Infinity,
    );
    return (
      points.every((row) => valid(row[i], limit)) &&
      (!isC || seconds(points[0][i]) !== seconds(points[1][i]))
    );
  });
}
export const durationError = (w: WaveProof) => w.seconds < 60 || w.seconds > 90;
export function qualifies(data: WorkData, kind: Kind, isC: boolean) {
  const v = answers(data);
  if (!inRange(v, data.waves, isC, kind)) return false;
  if (isC)
    return (
      present(v, "versionC", "changeC", "resultC", "side", "why") &&
      ["Giữ A", "Giữ B"].includes(v.take) &&
      ["Giữ bản C", "Quay lại " + v.take.at(-1)].includes(v.after)
    );
  return kind === "brief"
    ? present(v, "level", "take", "wins", "cost")
    : present(v, "choice", "why", "change", "tradeoff");
}
export function available(data: WorkData, kind: Kind, isC: boolean) {
  const v = answers(data);
  return (
    qualifies(data, kind, isC) &&
    (!isC || !!v.refAB) &&
    pair(v, isC).every((slot) =>
      data.waves.some(
        (w) => w.slot === slot && !durationError(w) && w.peak > 0,
      ),
    )
  );
}
function signature(data: WorkData, kind: Kind, isC: boolean) {
  const v = answers(data);
  return JSON.stringify([
    isC ? v.refAB : null,
    v[isC ? "lengthC" : "lengthAB"] ?? "4",
    isC ? v.after : kind === "demo" ? v.choice : v.take,
    pair(v, isC).map((slot) => data.waves.find((w) => w.slot === slot)),
    markers(v, isC, kind).map((row) => row.map(seconds)),
  ]);
}
// A reference is an immutable snapshot, never the last saved form by default.
export function reconcile(before: WorkData, next: WorkData, kind: Kind) {
  const v = answers(next),
    old = answers(before);
  const isC = (v.coachPair || old.coachPair) === "C";
  const changed =
    kind === "beat"
      ? before.pads.join("") !== next.pads.join("")
      : signature(before, kind, isC) !== signature(next, kind, isC) ||
        (!isC &&
          (v.coachControl !== old.coachControl ||
            v.coachOffset !== old.coachOffset)) ||
        (old.coachPair !== v.coachPair && !!old.coachPair);
  if (changed) {
    if (kind !== "beat" && v.coachId && old.blindNote === v.blindNote)
      next = withFields(next, { blindNote: "" });
    if (
      v.coachId === old.coachId &&
      v.coachId &&
      (old.coachRef || old.coachResult)
    ) {
      next = withFields(next, {
        coachRef: "",
        coachCheck: "yes",
        coachResult: "",
        coachDecision: "",
        coachReason: "",
        coachBalanced: "",
      });
    }
  }
  if (kind !== "brief" && kind !== "demo") return next;
  let result = next;
  for (const c of [false, true]) {
    const key = c ? "refC" : "refAB";
    if (
      answers(result)[key] &&
      (!available(result, kind, c) ||
        signature(before, kind, c) !== signature(result, kind, c))
    ) {
      result = withFields(result, { [key]: "" });
    }
  }
  return checkDelivery(before, result);
}
export function freshDraft(data: WorkData) {
  return {
    ...data,
    answers: data.answers.filter(
      (a) =>
        !/^final|^coach|^r[12]_|^ref(AB|C|Pack)$|^(vocal|instrumental)File$/.test(
          a.key,
        ),
    ),
  };
}
export function oldEvidence(data: WorkData) {
  const v = answers(data);
  return !!(
    data.waves.length &&
    (((v.take || v.choice) && !v.refAB) || (v.after && !v.refC))
  );
}
