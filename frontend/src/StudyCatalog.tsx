import { useLayoutEffect, useState, useEffect } from "react";
import {Duration} from "./StudyHome";
import {starts,choose,studyMinutes} from "./studyDecision";
import {useSearchParams} from "react-router-dom";
import { Link } from "react-router-dom";
import { searchText, symptoms } from "./studyReview";
import { root, modes, phases, scales } from "./studyLabels";
import { styleBriefs, gear } from "./styleBriefs";
import { StudyProgress } from "./StudyPortfolio";
import type { Practice, RecordEntry, UnitCard, Notebook } from "./models";
import { WaveFormat } from "./StudyMedia";
const diagnoses = [
  [
    "Từ dự án trống, phát và mở lại một WAV của bạn. Vướng ở đường tiếng hay bản xuất?",
    "Z01.08",
    "Z02.09",
  ],
  [
    "Làm vòng mới, gõ qua hai vòng rồi nghe mono. Vướng ở nhịp hay cân bằng?",
    "F01.01",
    "F05.05",
  ],
  [
    "Biến một loop thành demo có kết. Cú trống bị chìm hay đoạn sau chưa khác?",
    "P02.06",
    "P06.04",
  ],
  [
    "Nghe lại bản hoàn chỉnh sau khi nghỉ. Lời bị che hay đuôi bài bị cắt?",
    "I05.07",
    "I08.06",
  ],
  [
    "Đổi màu đệm cho một lead rồi kiểm ở loa khác. Vướng ở hòa âm hay khả năng chuyển hệ?",
    "A01.10",
    "A07.06",
  ],
  [
    "Tự thử giao lại một EP khi đổi yêu cầu. Khó diễn giải phản hồi hay đóng gói?",
    "R03.01",
    "R04.10",
  ],
];
export function Index({
  units,
  rows,
  resume,
}: {
  units: UnitCard[];
  rows: RecordEntry[];
  resume?: {resumeStudy:boolean;book?:Notebook;fromWork?:string};
}) {
  const [params,setParams]=useSearchParams();
  const q=params.get("search")??"";
  const update=(field:string,v:string)=>{
    const next=new URLSearchParams(params);
    if(v)next.set(field,v);else next.delete(field);
    setParams(next,{replace:true,state:resume});
  };
  useLayoutEffect(()=>{
    try{
      const item=sessionStorage.getItem("catalog11");
      if(item){
        sessionStorage.removeItem("catalog11");
        const el=document.getElementById("unit-"+item);
        const group=el?.closest("details");
        if(group)group.open=true;
        if(el)requestAnimationFrame(()=>{el.focus();el.scrollIntoView({block:"center"})});
      }
    }catch{/* storage is optional */}
  },[]);
  const [section,scope]=useState("");
  const [links,suggest]=useState<Practice[]>([]);
  useEffect(()=>{
    const controller=new AbortController();
    const timer=setTimeout(async()=>{
      if(q.trim().length<4) return;
      try{
        const res=await fetch("/api/v1/self/practice",{method:"POST",signal:controller.signal,
          headers:{"content-type":"application/json","x-classroom":"1"},
          body:JSON.stringify({question:q,module:section})});
        if(!res.ok)return;
        const found:Practice[]=await res.json();
        if(!controller.signal.aborted)suggest(found);
      }catch{ /* The text filter stays available offline. */ }
    },320);
    return ()=>{clearTimeout(timer);controller.abort();};
  },[q,section]);
  const recent = rows.at(-1);
  const time=Number(params.get("minutes"))||0;
  const kit=params.get("gear")??"",style=params.get("genre")??"";
  const filtered = units.filter(
    (t) =>
      (!kit || (kit === "basic" ? !gear(t.id) : gear(t.id).includes(kit))) &&
      (!style || ["P01.01", "A08.02", "A08.10"].includes(t.id)) &&
      (!time || studyMinutes(t) <= time) &&
      searchText(
        [t.id, t.goal, t.module, t.listen, symptoms[t.id], ...t.legacy].join(
          " ",
        ),
      ).includes(searchText(q)),
  );
  return (
    <>
      <h1>Bạn muốn làm gì hôm nay?</h1>
      <p><Link to="/learn/try">Thử làm nhạc ngay</Link> · <Link to="/learn/demo">Tạo demo 60–90 giây</Link> · <Link to="/learn/brief">Phối cho ca sĩ · Mô phỏng</Link></p>
      <Link className="action10" to={root + "/Z01.01"}>Tôi chưa từng dùng DAW</Link>
      <Link to="/learn/foundation">Buổi đầu · Luyện nền tảng</Link>
      <details open={params.get("start")==="demo"}><summary>Chọn điểm bắt đầu khác</summary><div className="starts">
        <Link to={root + "/P02.06"}>Tôi đã biết làm beat</Link>
        <strong>Hoàn thiện demo · Bạn đã có vòng lặp, bố cục hay bản thu?</strong>
        {Object.entries(starts).map(([label,id])=><span key={id}><Link state={resume} onClick={()=>choose(label)}
          to={id.startsWith("/")?id:root+"/"+id}>{label}</Link>{!id.startsWith("/")&&" · "+id}</span>)}
        <p>Nền cho đổi hòa âm · <Link state={resume} to={root+"/A01.01"}>Nốt neo</Link> · <Link state={resume} to={root+"/A01.02"}>Lực hút tới hợp âm phụ</Link></p>
      </div>
      <p>
        Muốn học tuần tự?{" "}
        <Link to={root + "/Z01.01"}>Bắt đầu từ thiết bị và mức nghe</Link> ·{" "}
        <Link to={root + "/I08.01"}>Chốt một bài đang dở</Link>
      </p>
      </details>
      {recent && (
        <p>
          <Link state={resume} to={root + "/" + recent.entry.unit}>
            Tiếp tục {recent.entry.unit} · {phases[recent.entry.state]}
          </Link>
        </p>
      )}
      <details>
        <summary>Kiểm tra trình độ</summary>
        {diagnoses.map(([task, ...ids], i) => (
          <p key={task}>
            Cấp {i} · {task}{" "}
            {ids.map((k) => (
              <Link key={k} to={root + "/" + k}>
                {units.find((t) => t.id === k)?.goal}{" "}
              </Link>
            ))}
          </p>
        ))}
        Chọn nơi bạn vướng, không cần hoàn thành bài trước. Tự khai không cấp
        chứng nhận.
      </details>
      <div className="snav">
        <label>
          Tìm theo mục tiêu
          <input value={q} onChange={(e) => {suggest([]);update("search",e.target.value)}} />
        </label>
        <label>
          Thể loại · đổi lời đề của 3 bài
          <select value={style} onChange={(ev) => update("genre",ev.target.value)}>
            <option value="">Mọi phong cách</option>
            {styleBriefs.map(([name]) => (
              <option key={name}>{name}</option>
            ))}
          </select>
        </label>
        <label>
          Thiết bị và điều kiện
          <select value={kit} onChange={(ev) => update("gear",ev.target.value)}>
            <option value="">Tất cả</option>
            <option value="basic">Bộ cơ bản</option>
            {["Phím đàn", "Mic", "giọng", "Hệ nghe", "cộng tác"].map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </label>
        <label>
          Thời gian tối đa · tổng đọc, tập và tự làm
          <select value={time} onChange={(e) => update("minutes",e.target.value)}>
            <option value={0}>Không giới hạn</option>
            {[15, 25, 45, 90, 180].map((n) => (
              <option key={n} value={n}>
                {n} phút
              </option>
            ))}
          </select>
        </label>
      </div>
      {time===15 && <p>Chỉ có 15 phút? <Link to={root+"/Z01.01"}>Mở Z01.01</Link>, kiểm tra đầu ra ở mức nhỏ rồi lưu nháp. Đây là một bước của bài.</p>}
      {(!!params.size || !!section) && <button onClick={()=>{setParams({},{state:resume});scope("");suggest([])}}>Xóa mọi bộ lọc</button>}
      {q.length>=4 && (!!links.length || !!section) && <section aria-label="Gợi ý theo tình huống">
        <label>Giới hạn gợi ý trong học phần <select value={section} onChange={e=>{suggest([]);scope(e.target.value)}}>
          <option value="">Toàn bộ giáo trình</option>
          {units.filter(u=>u.id.endsWith(".01")).map(u=><option key={u.id} value={u.id.slice(0,3)}>{u.module}</option>)}
        </select></label>
        {links.map(l=><p key={l.id}><Link to={root+"/"+l.id}>{l.goal}</Link> · {l.check}</p>)}
      </section>}
      <StudyProgress rows={rows} />
      {rows.length > 0 && (
        <details>
          <summary>Theo sản phẩm trong dự án này · tự khai</summary>
          {Array.from(
            new Set(rows.map((r) => r.entry.product.trim()).filter(Boolean)),
          ).map((name) => (
            <details key={name}>
              <summary>{name}</summary>
              {rows
                .filter((r) => r.entry.product.trim() === name)
                .map(({ entry: v, revision }) => (
                  <p key={v.unit + revision}>
                    <Link to={root + "/" + v.unit}>
                      {v.unit} · bản {revision}
                    </Link>{" "}
                    · {phases[v.state]} · {v.reason || "Còn thiếu quyết định"} ·{" "}
                    {v.result || "Kiểm lại sau sửa"}
                  </p>
                ))}
            </details>
          ))}
        </details>
      )}
      {style && (
        <p>
          Chỉ đổi lời đề của P01.01, A08.02 và A08.10. Để làm cả bài theo phong cách,
          mở <Link to="/learn/song">Làm bài nhạc đầu tiên</Link>.
        </p>
      )}
      {!filtered.length && !links.length && <p>Không có bài khớp. Thử bỏ một điều kiện lọc.</p>}
      {Array.from(new Set(filtered.map((t) => t.module))).map((m) => {
        const list = filtered.filter((t) => t.module === m);
        return (
          <details key={m} open={!!q || !!style || list.some(t=>t.id===recent?.entry.unit)}>
            <summary>
              Cấp {list[0].level} · {m} ({list.length})
            </summary>
            {list.map((t) => {
              const r = rows.filter((r) => r.entry.unit === t.id).at(-1);
              return (
                <p key={t.id}>
                  <Link id={"unit-"+t.id} state={{...resume,catalogSearch:params.toString()}} onClick={()=>{try{sessionStorage.setItem("catalog11",t.id)}catch{/* optional */}}}
                    to={
                      root +
                      "/" +
                      t.id +
                      (style ? "?style=" + encodeURIComponent(style) : "")
                    }
                  >
                    {t.id} · {t.goal}
                  </Link>{" "}
                  · <Duration card={t}/> · {modes[t.mode]}{" "}
                  {r && phases[r.entry.state]}
                </p>
              );
            })}
          </details>
        );
      })}
      <details>
        <summary>Hồ sơ tự kiểm · {rows.length} bản lưu</summary>
        {rows
          .slice()
          .reverse()
          .map((r) => (
            <History key={r.entry.unit + r.revision} row={r} />
          ))}
      </details>
      <div className="snav">
        <Link to="/progress/calendar">Lịch học và ôn</Link>
        <Link to="/learn/song">Làm bài nhạc đầu tiên</Link>
        <Link to="/learn">Cây kỹ năng</Link>
        <Link to="/practice/ear">Luyện tai</Link>
        <Link to="/studio/compare">So sánh mù</Link>
        <Link to="/studio/portfolio">Portfolio</Link>
      </div>
    </>
  );
}
export const participationLabels = {
  solo: "Tự thực hiện · không có người khác",
  scenario: "Mô phỏng · chưa có phản hồi thực",
  collaboration: "Có người tham gia · tự khai, chưa xác minh",
};

export function History({ row: r }: { row: RecordEntry }) {
  const e = r.entry;
  return (
    <details>
      <summary>
        {e.unit} · {e.product} · {phases[e.state]} · đề {e.brief} · v
        {r.revision}
      </summary>
      {new Date(r.saved).toLocaleString("vi")} · Hỗ trợ {e.help}/3 ·{" "}
      {e.independent ? "Tự khai làm lại độc lập" : "Luyện tập"}
      <p>
        {e.style} {e.observation} ·{" "}
        {e.ratings
          .map(
            (n, i) =>
              scales[i]?.[0] +
              " " +
              (n === -1 ? "chưa rõ" : n === -2 ? "không áp dụng" : n),
          )
          .join(" / ")}
      </p>
      {e.participant && (
        <p>Hình thức tham gia · {participationLabels[e.participant]}</p>
      )}
      {e.works?.map((w, i) => (
        <p key={i}>
          {w.code} {w.name} · {w.location} {w.delivery} · {w.origin} · {w.first}{" "}
          → {w.final} ·{" "}
          {w.source === "listener"
            ? "Người nghe tự khai"
            : w.source === "scenario"
              ? "Mô phỏng"
              : "Tự nghe"}{" "}
          · {w.response} · {w.receipt}
          {w.approach_a && <> · Hướng A · {w.approach_a}</>}
          {w.approach_b && <> · Hướng B · {w.approach_b}</>}
        </p>
      ))}
      <p>
        Phiên bản đề và tiêu chí · {e.version === 91 ? "9.1" : "1"} ·{" "}
        {e.challenge === "week"
          ? "Một tuần"
          : e.challenge === "recall"
            ? "48 giờ"
            : "Luyện"}
      </p>
      {e.answers?.map((a) => (
        <p key={a.prompt}>
          {a.prompt} · {a.value}
        </p>
      ))}
      {e.handover}
      <p>
        {e.context} {e.marker} {e.choice} {e.reason} {e.result} {e.confidence}{" "}
        {e.feedback}
      </p>
      {e.files.map((f) => (
        <p key={f.slot}>
          {f.slot} · {f.seconds.toFixed(2)} s · {f.rate} Hz ·{" "}
          {f.digest.slice(0, 10)} <WaveFormat proof={f} />
        </p>
      ))}
      {e.timing}
    </details>
  );
}
