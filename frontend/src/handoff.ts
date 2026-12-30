import type { WorkData, WorkLog } from "./models";
import { answers, withFields, type Fields } from "./work16";

export function finalLabel(v: Fields) {
  const slot = ["A", "B", "C"].includes(v.finalSlot)
    ? v.finalSlot
    : v.refPack && v.refPack === v.refC
      ? "C"
      : "";
  return slot
    ? "Bản giao đã chọn · " +
        slot +
        (v.finalSlot
          ? !v.finalDigest
            ? " · tự khai"
            : ""
          : " · tự kiểm theo sổ cũ")
    : "Chưa chốt bản giao";
}
export function diverges(v: Fields) {
  return (
    !!v.finalSlot &&
    ({ "Giữ bản C": "C", "Quay lại A": "A", "Quay lại B": "B" } as Fields)[
      v.after
    ] !== v.finalSlot
  );
}
export function choices(log: WorkLog, data: WorkData) {
  const list: { slot: string; revision: number; digest?: string }[] = [];
  for (const slot of ["A", "B", "C"]) {
    const now = data.waves.find((w) => w.slot === slot);
    const source = log.versions
      .slice()
      .reverse()
      .find((row) => {
        const v = answers(row.data);
        return (
          ["take", "region", "cost", "wins", "level"].every((k) =>
            v[k]?.trim(),
          ) &&
          (slot !== "C" || v.versionC?.trim()) &&
          row.data.waves.find((w) => w.slot === slot)?.digest === now?.digest
        );
      });
    if (source)
      list.push({ slot, revision: source.revision, digest: now?.digest });
  }
  return list;
}
const unbind = { refPack: "", vocalFile: "", instrumentalFile: "" };
const clear = {
  ...unbind,
  finalSlot: "",
  finalRevision: "",
  finalDigest: "",
  deliveryReason: "",
};
export function bind(
  data: WorkData,
  item?: ReturnType<typeof choices>[number],
) {
  return withFields(data, {
    ...clear,
    ...(item && {
      finalSlot: item.slot,
      finalRevision: String(item.revision),
      finalDigest: item.digest ?? "",
    }),
  });
}
export function checkDelivery(before: WorkData, data: WorkData) {
  const old = answers(before),
    v = answers(data);
  if (!v.finalSlot) {
    if (old.refC && !v.refC) return withFields(data, unbind);
    if (!v.refPack) return data;
  }
  if (
    v.finalSlot &&
    (v.finalDigest || undefined) !==
      data.waves.find((w) => w.slot === v.finalSlot)?.digest
  )
    return withFields(data, clear);
  const keys = [
    "finalSlot",
    "finalRevision",
    "finalDigest",
    "vocal",
    "instrumental",
    "vocalFile",
    "instrumentalFile",
    "vocalTest",
    "instrumentalTest",
    "stemPlan",
    "material",
    "after",
  ];
  if (v.stemPlan === "Có hẹn") keys.push("stemTest", "stems");
  if (
    v.refPack &&
    ((!v.finalSlot && v.refPack !== v.refC) ||
      keys.some((k) => v[k]?.trim() !== old[k]?.trim()) ||
      (!v.credit?.trim() && !!old.credit?.trim()) ||
      (!v.source?.trim() && !!old.source?.trim()) ||
      (diverges(v) && !v.deliveryReason?.trim()))
  )
    return withFields(data, { refPack: "" });
  return data;
}
export function another(data: WorkData) {
  const v = answers(data);
  const base = v.finalSlot === "C" ? "B" : v.finalSlot;
  const waves = data.waves.filter(
    (w) => w.slot !== "C" && !(v.finalSlot === "C" && w.slot === "B"),
  );
  const c = data.waves.find((w) => w.slot === "C");
  if (c && v.finalSlot === "C") waves.push({ ...c, slot: "B" });
  const remove =
    "refAB refC versionC changeC changed resultC control side after why scope ask extra decision offsetC offsetControl blindNote vocalTest instrumentalTest stemTest".split(
      " ",
    );
  return withFields(
    {
      ...data,
      waves,
      stage: 2,
      answers: data.answers.filter(
        (a) => !remove.includes(a.key) && !a.key.startsWith("coach"),
      ),
    },
    {
      ...clear,
      take: "Giữ " + base,
      wins: "",
      cost: "",
      roundBase: v.finalRevision,
    },
  );
}
