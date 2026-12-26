import {StudyHome} from "./StudyHome";
import { StudioRibbon } from "./StudioRibbon";
import { useState } from "react";
import { Link, Navigate, useParams, useSearchParams } from "react-router-dom";
import type { Library } from "./score";
import { request } from "./http";
import { ArrowLeft, ChevronRight } from "lucide-react";
import { LessonBody } from "./LessonBody";
import { SkillConstellation } from "./SkillConstellation";

type Props = { data: Library; refresh: () => void };
export function plain(s: string) {
  return s
    .toLowerCase()
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .replaceAll("đ", "d")
    .trim();
}

export function Journal({
  data,
  refresh,
  skill = "",
}: Props & { skill?: string }) {
  const [status, set] = useState("");
  async function add() {
    set("Đang ghi…");
    try {
      const { total } = await request<{ total: number }>("minutes", "POST", {
        expected: data.today,
        skill,
        minutes: 15,
      });
      set("Hôm nay đã ghi " + total + " phút");
      refresh();
    } catch {
      set("Chưa xác nhận. Kiểm tra lại tổng phút trước khi thử lại.");
      refresh();
    }
  }
  return (
    <div className="journal">
      <div className="tools">
        <button disabled={status === "Đang ghi…"} onClick={add}>
          Ghi thêm 15 phút{skill ? " cho bài này" : ""}
        </button>
        <small>{data.minutes} phút tuần này</small>
      </div>
      <span role="status">{status}</span>
    </div>
  );
}

function PathMap({data}:{data:Library}){
 const path=(data.path.length ? data.path : data.lessons.map(l=>l.id)).flatMap(id=>data.lessons.filter(l=>l.id===id))
 const current=path.find(l=>l.id===data.resume&&l.steps<3)??path.find(l=>l.steps<3)
 const due=data.lessons.filter(l=>l.due)
 const name=(id:string)=>data.lessons.find(l=>l.id===id)?.title
 return <section className="pathMap"><h2>Bạn đang ở đây</h2>
 {current?<p>{current.title} · {current.objective} <Link to={"/learn/"+current.id}>Mở bài</Link></p>:<p>Đã đủ bước trong chặng này.</p>}
 <small>Cần ôn · {due.map(l=>l.title).join(", ")||"Chưa có bài đến hạn"}</small>
 <SkillConstellation lessons={path} activeGoal={data.goal} resumeId={current?.id || data.resume} />
 <details><summary>Bản đồ lộ trình · {path.length} bài</summary>
 {path.map(l=><details key={l.id}><summary>{l.title} · {l.due?"Đến hạn ôn":l.confirmed?"Có minh chứng":l.steps>=3?"Đủ bước":l.steps?"Đang học":"Chưa học"}</summary>
 <p>Bài nền · {l.prerequisites.map(name).join(", ")||"Không yêu cầu"} <Link to={"/learn/"+l.id}>Học bài này</Link></p></details>)}
 </details></section>
}
export function Journey({ data, refresh }: Props) {
  const [params, setParams] = useSearchParams();
  const [status, set] = useState("");
  const q = params.get("q") || "";
  const full = params.has("all") || !data.path.length || !!q;
  const lessons = full
    ? data.lessons
    : data.path.flatMap((id) => data.lessons.filter((l) => l.id === id));
  const visible = lessons.filter((l) =>
    plain(l.title + " " + l.objective + " " + l.id).includes(plain(q)),
  );
  // Adjacent levels only. Reordering by category can break prerequisite order.
  const groups: {start:number;items:typeof visible}[]=[];
  visible.forEach((item,i)=>{
    if(item.level!==visible[i-1]?.level)groups.push({start:i,items:[]});
    groups[groups.length-1].items.push(item);
  });
  async function change(goal: string) {
    set("Đang lưu…");
    try {
      await request("goal/" + goal, "PUT");
      refresh();
      setParams({});
      set("Đã lưu mục tiêu");
    } catch {
      set("Không lưu được mục tiêu. Hãy chọn lại.");
    }
  }
  return (
    <>
      <StudioRibbon kind="learn" title="Hành trình của tôi"/>
      {!q&&<StudyHome data={data}/>}
      <div className="tools support11" role="group" aria-label="Công cụ học tập">
        <small>Bổ trợ</small>
        <Link to="/learn/self">Tự làm nhạc</Link>
        <Link to="/learn/song">Làm bài nhạc đầu tiên →</Link>
        <Link to="/learn/start">Buổi học đầu tiên →</Link>
        <Link to="/learn/check">Khảo sát kiến thức →</Link>
        <Link to="/studio/analyze?workshops=1">Lộ trình theo dòng nhạc →</Link>
        <Link to="/learn/course">Giáo trình của tôi →</Link>
      </div>
      {!q && <PathMap data={data}/>}
      <label>
        Mục tiêu học
        <select
          value={data.goal}
          disabled={status === "Đang lưu…"}
          onChange={(e) => change(e.target.value)}
        >
          <option value="" disabled>
            Chọn khi bạn sẵn sàng
          </option>
          {data.lessons.map((l) => (
            <option value={l.id} key={l.id}>
              {l.title}
            </option>
          ))}
        </select>
      </label>
      <span role="status">{status}</span>
      {!q && data.resume && (
        <Link className="row" to={"/learn/" + data.resume}>
          Tiếp tục · {data.lessons.find((l) => l.id === data.resume)?.title}
        </Link>
      )}
      {!q && data.suggested.length > 0 && (
        <details>
          <summary>Gợi ý hôm nay</summary>
          {data.suggested.map((id) => {
            const lesson = data.lessons.find((l) => l.id === id);
            return (
              lesson && (
                <Link key={id} to={"/learn/" + id}>
                  {lesson.title} · {lesson.reason}
                </Link>
              )
            );
          })}
        </details>
      )}
      <div className="tools">
        <input
          aria-label="Tìm bài"
          type="search"
          placeholder="Tìm bài, có hoặc không dấu"
          value={q}
          onChange={(e) =>
            setParams(e.target.value ? { q: e.target.value } : {}, {
              replace: true,
            })
          }
        />
        {data.goal && (
          <button onClick={() => setParams(full ? {} : { all: "1" })}>
            {full ? "Về mục tiêu" : "Toàn bộ bài"}
          </button>
        )}
      </div>
      {!full && (
        <p>Học từ trên xuống để đi qua các bài nền trước khi đến mục tiêu.</p>
      )}
      {!visible.length && <p>Không tìm thấy bài. Thử từ khóa ngắn hơn.</p>}
      {groups.map(({start,items})=>(
        <details key={items[0].id} className="skillGroup11"
          open={!!q || !start || items.some(l=>l.steps>0||l.due||l.id===data.resume)}>
          <summary>{items[0].level} · {items.filter(l=>l.steps===3).length}/{items.length} kỹ năng đủ bước</summary>
          {items.map((l,i)=><Link key={l.id}
            to={"/learn/" + l.id}
            className={
              "row lessonNode" +
              (l.confirmed
                ? " nodeConfirmed"
                : l.due
                  ? " nodeDue"
                  : l.steps === 3
                    ? " nodeDone"
                    : "")
            }
          >
            <b>{String(start + i + 1).padStart(2, "0")}</b>
            <div>
              {l.title}
              <br />
              <small>
                {l.minutes} phút ·{" "}
                {l.steps === 3 ? "Đã lưu đủ bước" : l.steps + "/3 bước"}
                {l.due ? " · Đến hạn ôn" : ""}
                {l.confirmed ? " · Có minh chứng thành thạo" : ""}
              </small>
            </div>
            <ChevronRight />
          </Link>)}
        </details>
      ))}
    </>
  );
}

export function Preview({ data, refresh }: Props) {
  const { id } = useParams();
  const l = data.lessons.find((x) => x.id === id);
  if (!l) return <Navigate to="/learn" replace />;
  return (
    <>
      <Link to="/learn">
        <ArrowLeft />
        Hành trình
      </Link>
      <h1>{l.title}</h1>
      <b>{l.minutes} PHÚT</b>
      <p>{l.objective}</p>
      {l.id === "groove" && (
        <Link className="cta" to="/studio?task=split">
          Luyện nhịp với hi-hat
        </Link>
      )}
      {l.id === "midi_edit" && (
        <Link className="cta" to="/practice/clap">
          Căn nhịp tiếng vỗ tay
        </Link>
      )}
      {l.id === "piano_triads" && (
        <Link className="cta" to="/practice/triad">
          Dựng hợp âm Đô trưởng
        </Link>
      )}
      {l.id === "bass_808" && (
        <Link className="cta" to="/practice/bass">
          Rút ngắn nốt bass
        </Link>
      )}
      <Link to={"/learn/self/"+l.id}>Thực hành độc lập trên FL Studio</Link>
      <LessonBody key={l.id} id={l.id} refresh={refresh} />
      {l.reason && <p>{l.reason}</p>}
      {!!l.prerequisites.length && <h3>Bài nền</h3>}
      {l.prerequisites.map((id) => (
        <Link className="row" key={id} to={"/learn/" + id}>
          {data.lessons.find((x) => x.id === id)?.title}
        </Link>
      ))}
      <Journal key={"minutes-" + id} data={data} refresh={refresh} skill={id} />
    </>
  );
}
