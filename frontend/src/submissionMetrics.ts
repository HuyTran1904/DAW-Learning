import type { Lesson, ReviewMetric } from "./models";

export type Entry = ReviewMetric & { date: number; note: string };
export const capacity = 48;
export const measures = {
  groove: {
    name: "Nhịp MIDI",
    unit: "ms",
    skill: "groove",
    title: "Độ lệch tuyệt đối trung vị so với lưới đích",
    check:
      "So đầu và cuối câu với click. Một độ trễ đều có thể là chủ ý. Kiểm tra lại swing và mốc đầu.",
  },
  reference: {
    name: "So hai MIDI",
    unit: "ms",
    skill: "keyboard_timing",
    title: "Độ lệch tuyệt đối trung vị của nốt ghép được",
    check:
      "Nghe riêng các nốt thiếu hoặc thừa. Ghép trong ±120 ms có thể nhầm khi hai nốt quá gần.",
  },
  melody: {
    name: "Giọng đơn và MIDI",
    unit: "cent",
    skill: "melody",
    title: "Độ lệch cao độ tuyệt đối trung vị",
    check:
      "Chỉ tính nốt đủ ổn định. Hát lại với phím đàn và chú ý nốt luyến hoặc sai quãng tám.",
  },
  voicing: {
    name: "Bè MIDI",
    unit: "bán cung",
    skill: "voice_leading",
    title: "Độ rộng trung vị ở các mốc có nhiều nốt",
    check:
      "Độ rộng còn phụ thuộc pedal và cách xếp bè. Hát bè trên khi chuyển hợp âm.",
  },
  lowend: {
    name: "Kick và bass",
    unit: "s",
    skill: "sidechain",
    title: "Khoảng chồng dải trầm liên tục dài nhất",
    check:
      "Cùng đạt 20% năng lượng dải trầm chưa chứng minh che tiếng. So từng stem với bản ghép.",
  },
  vocal: {
    name: "Lead và backing",
    unit: "s",
    skill: "vocal_arrangement",
    title: "Khoảng chồng phổ liên tục dài nhất",
    check:
      "Chồng phổ chưa nói lên độ rõ lời. Nghe cùng một chữ khi bật và tắt bè phụ.",
  },
  arrangement: {
    name: "Verse và hook",
    unit: "dB",
    skill: "arrangement",
    title: "RMS của hook trừ verse",
    check: "Độ lớn không đo độ dễ nhớ. Cân mức và hát lại hook sau mỗi bản.",
  },
} as const;

export function readEntries(items: unknown): Entry[] {
  if (!Array.isArray(items) || items.length > capacity) throw Error();
  return items
    .map((r): Entry => {
      if (
        !r ||
        typeof r.kind !== "string" ||
        !Object.hasOwn(measures, r.kind) ||
        typeof r.target !== "string" ||
        !/^[a-f0-9]{64}$/.test(r.target) ||
        typeof r.setup !== "string" ||
        !r.setup.trim() ||
        r.setup.length > 160 ||
        typeof r.note !== "string" ||
        r.note.length > 100 ||
        !Number.isSafeInteger(r.date) ||
        r.date < 0 ||
        r.date > 8640000000000000 - 604800000 ||
        !Number.isFinite(r.value) ||
        Math.abs(r.value) > 1000000 ||
        (r.kind !== "arrangement" && r.value < 0) ||
        ![r.used, r.total, r.extra ?? 0].every(
          (n) => Number.isSafeInteger(n) && n >= 0 && n <= 20000,
        ) ||
        !r.used ||
        r.used > r.total
      )
        throw Error();
      return {
        kind: r.kind,
        target: r.target,
        setup: r.setup,
        value: r.value,
        used: r.used,
        total: r.total,
        extra: r.extra ?? 0,
        date: r.date,
        note: r.note,
      };
    })
    .sort((a, b) => b.date - a.date);
}
export function compareMetric(current: ReviewMetric, previous: Entry) {
  if (
    current.kind !== previous.kind ||
    current.target !== previous.target ||
    current.setup !== previous.setup ||
    current.total !== previous.total
  )
    return;
  if ([current, previous].some((m) => m.used !== m.total || !!m.extra)) return;
  return Number((current.value - previous.value).toFixed(4));
}
export function displayValue(m: ReviewMetric, value = m.value) {
  return Number(value.toFixed(2)) + " " + measures[m.kind].unit;
}
export function dayOf(date: number) {
  return new Date(date).toLocaleDateString("vi-VN", {
    timeZone: "Asia/Ho_Chi_Minh",
  });
}
export function nextLesson(
  lessons: Lesson[],
  kind: ReviewMetric["kind"],
): Lesson | undefined {
  const seen = new Set<string>();
  function visit(id: string): Lesson | undefined {
    if (seen.has(id)) return;
    seen.add(id);
    const l = lessons.find((item) => item.id === id);
    if (!l) return;
    for (const req of l.prerequisites) {
      const pre = lessons.find((item) => item.id === req);
      if (pre && (pre.steps < 3 || pre.due)) {
        const next = visit(req);
        if (next) return next;
      }
    }
    return l;
  }
  return visit(measures[kind].skill);
}

export function reviewRecall(
  question: string,
  rows: Entry[],
  lessons: Lesson[],
): string | undefined {
  if (
    !rows.length ||
    /\d|\b(?:tep|file|ban a|ban b|dap an|giay|mono|stereo|lufs|peak|eq|thu am|spectrum|the loai|bo qua quy tac)\b/.test(
      question,
    )
  )
    return;
  const progress =
    /\b(?:tien bo|tien trien|ket qua luyen|lich su nop|lan nop|bai nop|lan truoc|lan do|so voi hom qua)\b/.test(
      question,
    );
  const planning =
    /\b(?:ngay mai|tiep theo|hom sau)\b/.test(question) &&
    /\b(?:luyen|hoc|on)\b/.test(question);
  if (!progress && !planning) return;
  const specific = rows.filter((r) => {
    switch (r.kind) {
      case "groove":
        return /\b(nhip|groove|phach|swing)\b/.test(question);
      case "reference":
        return /\b(mau dich|so hai midi)\b/.test(question);
      case "voicing":
        return /\b(be midi|hop am|voicing)\b/.test(question);
      case "melody":
        return /\b(cao do|giong don|hat)\b/.test(question);
      case "lowend":
        return /\b(bass|kick)\b/.test(question);
      case "vocal":
        return /\b(lead|backing|be hat)\b/.test(question);
      case "arrangement":
        return /\b(verse|hook|bo cuc)\b/.test(question);
    }
  });
  const filtered = specific.length
    ? specific
    : /\bmidi\b/.test(question)
      ? rows.filter((r) => ["reference", "groove", "voicing"].includes(r.kind))
      : rows;
  if (
    !specific.length &&
    /\b(nhip|groove|phach|swing|mau dich|hop am|voicing|cao do|giong don|hat|bass|kick|lead|backing|verse|hook|bo cuc)\b/.test(
      question,
    )
  )
    return;
  const current = filtered[0];
  if (!current) return;
  const m = measures[current.kind];
  const intro =
    m.name +
    " · " +
    dayOf(current.date) +
    " · " +
    m.title +
    " " +
    displayValue(current) +
    ". ";
  if (planning) {
    const lesson = nextLesson(lessons, current.kind);
    return (
      intro +
      "Ngày mai thử lại trong 5 phút. " +
      (lesson ? "Ôn " + lesson.title + ". " : "") +
      (nextPractice(filtered)?.task ?? "") + " " +
      m.check
    );
  }
  const prior = filtered.find(
    (r) =>
      dayOf(r.date) !== dayOf(current.date) &&
      r.date < current.date &&
      compareMetric(current, r) !== undefined,
  );
  if (!prior)
    return intro + "Chưa có hai ngày đủ mốc cùng đích để đối chiếu. " + m.check;
  return (
    intro +
    "Ngày " +
    dayOf(prior.date) +
    " đo được " +
    displayValue(prior) +
    ". Chỉ so nếu đây là cùng bài. Hai lượt chưa xác nhận thành thạo. " +
    m.check
  );
}

export function nextPractice(rows:Entry[]){
  const sorted=[...rows].sort((a,b)=>b.date-a.date);
  const current=sorted[0];
  if(!current)return;
  const m=measures[current.kind];
  const comparable=sorted.filter(r=>compareMetric(current,r)!==undefined);
  const days=new Set<string>();
  const daily=comparable.filter(r=>{
    const day=dayOf(r.date);
    if(days.has(day))return false;
    days.add(day);
    return true;
  });
  const timing=["groove","reference","melody"].includes(current.kind);
  const reduced=timing && daily.length>=2 && current.value<daily[1].value;
  const why=daily.length<2
    ?"Chưa có hai ngày đo đủ mốc cùng thiết lập."
    :days.size+" ngày cùng thiết lập · "+displayValue(daily[1])+" → "+displayValue(current)+".";
  const task=reduced
    ?"Độ lệch đã giảm. Thử với một câu mới ở cùng tốc độ trước khi tăng độ khó."
    :daily.length<2?"Đo lại cùng câu vào ngày khác. Giữ nguyên mốc và thiết lập."
    :"Thử một thay đổi trên bản sao, sau đó đảo thứ tự nghe A/B.";
  return {why,task,check:m.check,title:m.name,days:days.size};
}
