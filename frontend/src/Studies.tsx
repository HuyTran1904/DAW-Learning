import {useEffect,useRef,useState} from "react";
import { CoachPlayer } from "./CoachPlayer";
import type { Book, CoachClip, Report75 } from "./models";
import "./studies.css";

type Identity = Pick<Book,"profile"|"project"|"style">;
const tasks={
  voices:["Xếp bè trên bass","Giữ bass và đưa ba bè về thế gần của mẫu đích."],
  hats:["Cụm hi-hat cuối ô","Thêm hai nhát hi-hat ở phách 4 ô 4 cho bốn nhát cách đều."],
  hook:["Đón phách vào hook","Dời hợp âm thứ hai của ô 4 từ phách 3 lên nửa sau phách 2."],
};
type Goal=Report75["kind"];

export function Studies(props:Identity){
  const [open,toggle]=useState(false);
  const kind:Goal=props.style==="trap"?"hats":props.style==="pop"||props.style==="ballad"?"hook":"voices";
  return <details className="studies" onToggle={e=>toggle(e.currentTarget.open)}>
    <summary>Bài MIDI 4 ô · {tasks[kind][0]}</summary>
    {open && <Workshop {...props} kind={kind}/>}
  </details>;
}

function Workshop({kind}:Identity & {kind:Goal}){
  const [sample,setSample]=useState<CoachClip[]>([]);
  const [a,setA]=useState<File>();
  const [b,setB]=useState<File>();
  const [reply,setReply]=useState<Report75>();
  const [status,say]=useState("");
  const [busy,wait]=useState(false);
  const [ready,confirm]=useState(false);
  const [selected,select]=useState("");
  const controller=useRef<AbortController | null>(null);
  const url="/api/v1/studies/"+kind;
  useEffect(()=>{
    const load=new AbortController();
    fetch(url,{signal:load.signal}).then(r=>{if(!r.ok) throw Error();return r.json()})
      .then(items=>{if(!load.signal.aborted)setSample(items)})
      .catch(()=>{if(!load.signal.aborted)say("Chưa tải được mẫu. Đóng rồi mở lại bài.")});
    return ()=>{load.abort();controller.current?.abort()};
  },[url]);
  async function send(first:File,second?:File){
    if(first.size===0||second?.size===0||Math.max(first.size,second?.size??0)>524288){
      say("Mỗi tệp cần MIDI có dữ liệu, tối đa 512 KiB.");return;
    }
    controller.current?.abort();
    window.dispatchEvent(new Event("stopcoach"));
    const abort=new AbortController();
    controller.current=abort;
    wait(true);say("Đang đo tại máy…");
    try{
      const res=await fetch(url+"?size="+first.size,{method:"POST",headers:{"x-classroom":"1"},
        signal:abort.signal,body:second?new Blob([first,second]):first});
      const data=await res.json();
      if(abort.signal.aborted)return;
      if(!res.ok){say(typeof data.detail==="string"?data.detail:"Không đọc được tệp. Giữ kết quả cũ.");return}
      const report:Report75=data;
      setA(first);setB(second);setReply(report);select(report.priority);
      say(second?"Đã so cùng vị trí trên A và B.":"Đã đo A. Nghe lại trước khi sửa và nộp B.");
    }catch{if(!abort.signal.aborted)say("Chưa nhận được kết quả. Bản trước vẫn được giữ.")}
    finally{if(controller.current===abort)wait(false)}
  }
  const row=reply?.findings.find(m=>m.id===selected);
  const region=reply?.regions.find(r=>r.bar===row?.bar);
  const changed=reply?.findings.filter(m=>m.b!==null&&m.b!==m.a)??[];
  const matched=reply?.findings.filter(m=>(m.b??m.a)===0).length;
  return <>
    <p>{tasks[kind][1]} Bài riêng 120 BPM, khác với tempo dự án.</p>
    {sample.length===2&&<>
      <CoachPlayer clips={sample} range={[0,8]} say={say}/>
      <div className="tools">{sample.map((c,i)=><a key={c.name} href={"data:audio/midi;base64,"+c.midi}
        download={kind+(i?"-target":"-start")+".mid"}>Tải {i?"đích":"đề"} MIDI</a>)}</div>
    </>}
    <p>Nhập đề vào FL Studio, sửa trong Piano roll và xuất bốn ô từ đầu. Giữ kênh 1 cho hợp âm, 2 cho bass và 10 cho trống.</p>
    <label><input type="checkbox" checked={ready} disabled={busy} onChange={e=>confirm(e.target.checked)}/>
      Tôi chọn mục tiêu này, đã kiểm kênh, 4/4, 120 BPM và mốc đầu tại tick 0</label>
    <div className="tools">
      {["A","B"].map((slot,i)=><label key={slot}>Bản MIDI {slot}
        <input type="file" accept=".mid,.midi" disabled={!ready||busy||!!i&&!a} onChange={e=>{
          const file=e.target.files?.[0];e.target.value="";
          if(file)void (i&&a?send(a,file):send(file));
        }}/></label>)}
      {b&&a&&<button type="button" disabled={busy} onClick={()=>void send(a)}>Quay lại A</button>}
      {busy&&<button type="button" onClick={()=>{controller.current?.abort();wait(false);say("Đã hủy. Giữ bản trước.")}}>Hủy</button>}
    </div>
    <p role="status">{status}</p>
    {reply&&row&&region&&<section className="measured">
      <strong>{matched}/{reply.findings.length} vị trí khớp mục tiêu · {b?"B":"A"}</strong>
      <p>{matched===reply.findings.length?"Đã khớp bài này. Thử lại khi ẩn mẫu đích và tự đếm phách.":"Chọn từng vị trí để nghe lại và kiểm tra số đo."}</p>
      <div className="tools">{reply.findings.map(m=><button type="button" key={m.id} aria-pressed={selected===m.id}
        onClick={()=>select(m.id)}>Ô {m.bar}{kind==="voices"?" · bè "+m.id.slice(-1):""} · {
          m.b!==null&&Math.abs(m.b)>Math.abs(m.a)?"Lệch hơn":m.b!==null&&Math.abs(m.b)<Math.abs(m.a)?"Gần hơn":(m.b??m.a)===0?"Khớp":"Kiểm tra"}</button>)}</div>
      <h3>Ô {row.bar} · A {row.a}{row.b!==null?" → B "+row.b:""} {row.unit}</h3>
      <p>{row.detail}</p>
      <CoachPlayer key={reply.revision+selected} clips={region.clips} range={[0,2]} say={say}/>
      <p>{row.check}</p>
      {changed.length>0&&<small>{changed.length} vị trí thay đổi. Kiểm tra cả những ô lệch hơn.</small>}
      <p>{reply.limit}</p>
    </section>}
  </>;
}
