import {Link} from "react-router-dom";
import {coachHeaders,ReviewTeaching,useProvider} from "./CloudCoach";
import {reviewAt,localDate} from "./studyReview";
import {useEffect,useRef,useState} from "react";
import { CoachPlayer } from "./CoachPlayer";
import type { Book, CoachClip, Report75 } from "./models";
import "./studies.css";
import {PracticeMemory} from "./PracticeMemory";
import {saveBlob} from "./song";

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
    {open && <Workshop key={JSON.stringify([props.profile,props.project,props.style,kind])} {...props} kind={kind}/>}
  </details>;
}

function Workshop({kind,profile,project,style}:Identity & {kind:Goal}){
  const [sample,setSample]=useState<CoachClip[]>([]);
  const [independent,setIndependent]=useState(false);
  const [intentChanged,setIntentChanged]=useState(false);
  const independentTitle=useRef<HTMLHeadingElement>(null);
  useEffect(()=>{if(independent)independentTitle.current?.focus()},[independent]);
  const [a,setA]=useState<File>();
  const [b,setB]=useState<File>();
  const [reply,setReply]=useState<Report75>();
  const [status,say]=useState("");
  const [busy,wait]=useState(false);
  const [failed,retry]=useState<{a:File;b?:File;why:boolean}>();
  const provider=useProvider();
  const [override,enable]=useState<boolean>();
  const local=!independent&&(override??provider?.provider==="ollama");
  const cloud=!independent&&!local&&provider?.provider==="gemini";
  const [swing,setSwing]=useState(false);
  const [share,setShare]=useState(false);
  const [memory,rememberGoal]=useState<{rev:string;at:number;ids:string[]}[]>([]);
  const [on,setOn]=useState(false);
  const [whyResult,showWhy]=useState<Report75>();
  const [key,identify]=useState("");
  const [saved,remember]=useState<string[]>([]);
  useEffect(()=>{
    let active=true;
    const id=JSON.stringify([profile,project,style,kind].map(v=>v.trim().normalize("NFC").toLowerCase()));
    if(!crypto.subtle){say("Cần mở trên localhost để lưu lịch ôn.");return}
    crypto.subtle.digest("SHA-256",new TextEncoder().encode(id)).then(hash=>{
      if(!active)return;
      const k="study76."+Array.from(new Uint8Array(hash)).join("-");
      const read=()=>{
        try{
          const data:unknown=JSON.parse(localStorage.getItem(k)??"[]");
          remember(Array.isArray(data)?data.filter(v=>typeof v==="string").slice(0,12):[]);
        }catch{say("Không mở được lịch ôn trên máy.")}
      };
      identify(k);read();
      try{
        const m=JSON.parse(localStorage.getItem(k+".goals")||"null");
        if(m&&Array.isArray(m.rows)&&m.rows.every((r:{ids:string[];rev:string;at:number})=>
          Array.isArray(r?.ids)&&r.ids.every(id=>/^b[1-4]-(grid|entry|v[123])$/.test(id))&&
          typeof r.rev==="string"&&/^[a-f0-9]{24}$/.test(r.rev)&&Number.isFinite(r.at))){
          rememberGoal(m.rows.slice(0,12));setOn(m.enabled===true);
        }
      }catch{say("Không đọc được ghi nhớ mục tiêu.")}
    });
    return ()=>{active=false};
  },[kind,profile,project,style]);
  function updateMemory(enabled:boolean,rows:typeof memory){
    try{
      if(!enabled&&!rows.length)localStorage.removeItem(key+".goals");
      else localStorage.setItem(key+".goals",JSON.stringify({enabled,rows}));
      setOn(enabled);rememberGoal(rows);
      if(!enabled||!rows.length)setShare(false);
    }catch{say("Không lưu được mục tiêu trên trình duyệt này.")}
  }
  function store(history:string[]){
    try{
      if(history.length)localStorage.setItem(key,JSON.stringify(history));
      else localStorage.removeItem(key);
      remember(history);
      say(history.length?"Đã lưu số đo trên trình duyệt này.":"Đã xóa lịch ôn.");
    }catch{say("Không lưu được. Kiểm tra quyền lưu của trình duyệt.")}
  }
  async function restoreSchedule(file:File){
    try{
      if(file.size>256*1024)throw Error();
      const copy=JSON.parse(await file.text());
      if(copy?.version!==1||copy.key!==key||!Array.isArray(copy.items)||copy.items.length>12||
        !copy.items.every((x:unknown)=>typeof x==="string"&&x.length<=5000&&x.trim()))throw Error();
      const merged=Array.from(new Set<string>([...saved,...copy.items]));
      if(merged.length>12){
        say("Gộp sẽ vượt quá 12 lượt. Giữ nguyên lịch và tệp sao lưu.");return;
      }
      store(merged);
    }catch{say("Không khớp sổ, phong cách hoặc định dạng lịch ôn. Giữ nguyên dữ liệu.")}
  }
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
  async function send(first:File,second?:File,why=false,offline=false){
    retry(undefined);
    if(first.size===0||second?.size===0||Math.max(first.size,second?.size??0)>524288){
      say("Mỗi tệp cần MIDI có dữ liệu, tối đa 512 KiB."+(reply?" Đang xem bản trước.":""));return;
    }
    controller.current?.abort();
    window.dispatchEvent(new Event("stopcoach"));
    const abort=new AbortController();
    controller.current=abort;
    wait(true);showWhy(undefined);say(local?"Đang xử lý cục bộ · CPU":"Đang đo tại máy…");
    try{
      const res=await fetch(url+"?size="+first.size+"&local="+local+"&why="+why+"&swing="+swing,{method:"POST",headers:{"x-classroom":"1",...coachHeaders(cloud&&!offline?provider:undefined)},
        signal:abort.signal,body:second?new Blob([first,second]):first});
      const data=await res.json();
      if(abort.signal.aborted)return;
      if(!res.ok){say(typeof data.detail==="string"?data.detail+(reply?" Đang xem kết quả trước.":""):"Không đọc được tệp. Giữ kết quả cũ.");return}
      const report:Report75=data;
      if(on&&!why&&!memory.some(m=>m.rev===report.performance)){
        const ids=report.findings.filter(m=>(m.b??m.a)!==0).map(m=>m.id);
        updateMemory(true,[{rev:report.performance,at:Date.now(),ids},...memory].slice(0,12));
      }
      setIntentChanged(false);setA(first);setB(second);setReply(report);manual(false);explain('');select(report.priority);
      say(second?"Đã so cùng vị trí trên A và B.":"Đã đo A. Nghe lại trước khi sửa và nộp B.");
    }catch{if(!abort.signal.aborted){
      retry({a:first,b:second,why});
      say("Chưa nhận được kết quả. Bản trước vẫn được giữ.");
    }}
    finally{if(controller.current===abort)wait(false)}
  }
  const [picked,manual]=useState(false);
  const [here,explain]=useState("");
  async function whyHere(){
    if(!a||!reply)return;
    controller.current?.abort();
    const signal=new AbortController();
    controller.current=signal;
    wait(true);say("Đang kiểm tra vị trí…");
    try{
      const params=new URLSearchParams({size:String(a.size),why:"true",selected,revision:reply.revision,swing:String(swing)});
      const res=await fetch(url+"?"+params,{method:"POST",headers:{"x-classroom":"1",...coachHeaders(cloud?provider:undefined),...(on&&share&&repeated.includes(selected)&&memory.some(m=>m.rev===reply.performance&&m.ids.includes(selected))?{"x-share-repeat":"1"}:{})},signal:signal.signal,body:b?new Blob([a,b]):a});
      const data=await res.json();
      if(signal.signal.aborted)return;
      if(!res.ok||data.revision!==reply.revision)throw Error();
      showWhy(data);explain(data.advice);say("");
    }catch{if(!signal.signal.aborted)say("Không xác nhận được vị trí trên bản nộp này. Kiểm kết nối và chọn lại.")}
    finally{if(controller.current===signal)wait(false)}
  }
  const repeated=[...new Set(memory.flatMap(m=>m.ids))].filter(id=>
    new Set(memory.filter(m=>m.ids.includes(id)).map(m=>m.rev)).size>=2);
  const row=reply?.findings.find(m=>m.id===selected);
  const region=reply?.regions.find(r=>r.bar===row?.bar);
  const changed=reply?.findings.filter(m=>m.b!==null&&m.b!==m.a)??[];
  const matched=reply?.findings.filter(m=>(m.b??m.a)===0).length;
  return <>
    {cloud&&<p>Gửi số đo vị trí và mục tiêu tới {provider.model} khi nộp hoặc hỏi · dự phòng {provider.estimate} USD mỗi lượt.</p>}
    {kind==="hats"&&<label><input type="checkbox" checked={swing} disabled={busy} onChange={e=>{
        setSwing(e.target.checked);
        showWhy(undefined);
        if(reply){
          setIntentChanged(true);
          setReply({...reply,lesson11:null,cloud:null,trace12:[],sources12:[]});
          explain("");
          say("Đã đổi ý định. Số đo giữ nguyên. Bấm Vì sao ở đây để nghe giải thích theo mục tiêu mới.");
        }
      }}/>Tôi chủ động dùng swing</label>}
    {!independent&&<details>
      <summary>Ghi nhớ mục tiêu trên máy</summary>
      <label><input type="checkbox" checked={on} disabled={!key||busy} onChange={e=>updateMemory(e.target.checked,memory)}/>Lưu theo hồ sơ và bài này</label>
      <p>{tasks[kind][1]} · {memory.length} phiên bản khác nhau. Không suy ra thành thạo.</p>
      {!!memory.length&&<>
        <p>{repeated.length?"Khác mẫu ở nhiều bản · "+repeated.join(", "):"Chưa có khác biệt lặp lại."} Thử tiếp · {repeated.length?"nghe riêng ô liên quan rồi so với đích":"tự dựng lại bốn ô không nhìn mẫu"}.</p>
        <p>Ôn sau 48 giờ · {localDate(reviewAt(memory[0].at,false))} và 7 ngày · {localDate(reviewAt(memory[0].at,true))}</p>
        {cloud&&on&&<label><input type="checkbox" checked={share} onChange={e=>setShare(e.target.checked)}/>Chia sẻ việc lệch lặp lại khi hỏi tại vị trí đó</label>}
        <button disabled={busy} onClick={()=>updateMemory(false,[])}>Xóa ghi nhớ</button>
      </>}
    </details>}
    <p>{!independent&&tasks[kind][1]} Bài riêng 120 BPM, khác với tempo dự án. {kind==="hats"&&"Ghép cùng nốt 42, kênh 10 trong ±60 tick ở PPQ 480 kể cả qua vạch ô. Bài lưới yêu cầu lệch 0 tick."}</p>
    {independent&&<section className="practice12">
      <h3 tabIndex={-1} ref={independentTitle}>Tự làm lại từ trí nhớ</h3>
      <p>{kind==="hats"?"Tạo Pattern trống, đếm bốn ô rồi gõ lại hi-hat. Nghe hai lần trước khi nhìn lưới.":
        kind==="voices"?"Giữ bass của đề, ẩn ba bè cũ rồi hát đường trên. Tự xếp lại ba bè ở đầu mỗi ô.":
        "Giữ cao độ và độ dài hợp âm của đề. Gõ nhịp lấy đà rồi tự đặt lần vào thứ hai ở ô cuối."}</p>
      <p>Dự đoán trước rồi nộp bản mới vào A. Lượt này chạy trên máy và tắt AI.</p>
      <button type="button" disabled={busy} onClick={()=>{setIndependent(false);confirm(false)}}>Xem lại mẫu</button>
    </section>}
    {!independent&&<p>{kind==="voices"?"Hát riêng bè trên trước khi sửa. Đừng bỏ nốt cọ chỉ vì nó khác mẫu.":
      kind==="hats"?"Đổi lực bằng Velocity, giữ nguyên đầu nốt. Muốn thử Swing, giữ lực và nghe khoảng cách giữa các nhát.":
      "Cân mức verse và chorus. Thử đổi mốc vào, rồi ngân lại hook sau khi tắt nhạc."}</p>}
    {!independent&&sample.length===2&&<>
      <CoachPlayer clips={sample} range={[0,8]} say={say}/>
      <div className="tools">{sample.map((c,i)=><a key={c.name} href={"data:audio/midi;base64,"+c.midi}
        download={kind+(i?"-target":"-start")+".mid"}>Tải {i?"đích":"đề"} MIDI</a>)}</div>
    </>}
    <p>{!independent&&"Nhập đề vào FL Studio, sửa trong Piano roll và xuất bốn ô từ đầu. "}Giữ kênh 1 cho hợp âm, 2 cho bass và 10 cho trống.</p>
    <label><input type="checkbox" checked={ready} disabled={busy} onChange={e=>confirm(e.target.checked)}/>
      Tôi chọn mục tiêu này, đã kiểm kênh, 4/4, 120 BPM và mốc đầu tại tick 0</label>
    {!independent&&<p><label><input type="checkbox" disabled={busy} checked={local} onChange={e=>enable(e.target.checked)}/>
      Dùng AI chấm trên máy · Qwen 4B · CPU</label></p>}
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
    {failed&&ready&&!busy&&<button type="button" onClick={()=>void send(failed.a,failed.b,failed.why,true)}>Thử lại bản MIDI trên máy</button>}
    {b&&reply&&<details>
      <summary>Chuẩn bị lần tự làm</summary>
      <label>B đã thay đổi ở ô nào? Bạn sẽ tự thử gì trên C?<textarea maxLength={600}/></label>
      <p>Đóng mẫu, dựng câu khác trong FL Studio rồi chọn chế độ tự làm. Chỉ ghi kết quả đo vào sổ nếu bạn muốn ôn lại.</p>
    </details>}
    <PracticeMemory key={String(independent)} profile={profile} a={a} b={b} report={reply} independent={independent}
      swing={swing} locked={busy||intentChanged}/>
    {(!independent||reply)&&<><label>Phục hồi lịch ôn của bài này
      <input type="file" disabled={!key||busy} accept=".json" onChange={e=>{
        const file=e.target.files?.[0];e.target.value="";if(file)void restoreSchedule(file)
      }}/>
    </label>
    {saved.length>0&&<details className="recall">
      <summary>Ôn lại số đo đã lưu ({saved.length})</summary>
      {saved.map(item=><p key={item}>{item}</p>)}
      <button type="button" onClick={()=>saveBlob(new Blob([JSON.stringify({version:1,key,items:saved})],{type:"application/json"}),"lich-on-"+kind+".json")}>Sao lưu lịch ôn</button>
      <button type="button" onClick={()=>store([])}>Xóa lịch ôn</button>
    </details>}</>}
    {reply&&row&&region&&<section className="measured">
      {whyResult?<ReviewTeaching report={whyResult}/>:selected===reply.priority&&<ReviewTeaching report={reply}/>}
      {intentChanged?<p>Đã đổi mục tiêu. Hãy xem số đo và chọn “Vì sao ở đây?” để kiểm lại.</p>:kind==="hats"&&swing?<p>Chênh lưới có thể là chủ ý. Nghe bản của bạn và bản đích thẳng, chú ý khoảng cách xen kẽ. Giữ cách nhún nếu hợp với bass.</p>:
        <p>{row.b===null?"Chưa có B để so.":row.direction==="equal"?"Đi ngang về độ lệch.":row.direction==="closer"?"Tiến bộ ở vị trí này.":row.direction==="farther"?"Xa đích hơn ở vị trí này.":"Chưa đủ cơ sở so sánh."}</p>}
      {!whyResult?.cloud&&!reply.cloud&&<p className="reviewSource">{reply.inference?.status==="applied"?"AI đã hỗ trợ":reply.inference?.status==="fallback"?"Đã quay về ngoại tuyến":"AI tắt"}
        {" · "}{reply.inference?.calls} lần suy luận · {reply.inference?.elapsed_ms} ms {reply.inference?.device}</p>}
      {!intentChanged&&<p>Nên sửa gì trước? · Ưu tiên ô {reply.findings.find(m=>m.id===reply.priority)?.bar} · {reply.advice}</p>}
      <div className="tools">
        <button type="button" disabled={!a||busy} onClick={()=>local&&!picked&&a?void send(a,b,true):void whyHere()}>Tại sao?</button>
        <button type="button" disabled={!a||busy} onClick={whyHere}>Vì sao ở đây?</button>
        <button type="button" disabled={busy} onClick={()=>{showWhy(undefined);manual(false);select(reply.priority);explain("")}}>Nên sửa gì trước?</button>
        <button type="button" disabled={!key||busy} onClick={()=>{
          const line=reply.findings.map(m=>m.id+" · A "+m.a+(m.b===null?"":" → B "+m.b)+" "+m.unit).join(" / ");
          store([line,...saved.filter(s=>s!==line)].slice(0,12));
        }}>Lưu số đo để ôn</button>
      </div>
      <small>Chỉ lưu tối đa 12 lượt trên trình duyệt theo hồ sơ và bài. Không lưu MIDI, không dùng để train, không cộng XP.</small>
      {!intentChanged && reply.practice13 && <Link to={"/learn/self/"+reply.practice13.id}>Tự luyện · {reply.practice13.goal}</Link>}
      <strong className="matchCount">{matched}/{reply.findings.length} vị trí khớp mục tiêu · {b?"B":"A"}</strong>
      <p>{matched===reply.findings.length?"Đã khớp bài này. Lần sau, hãy thử tự đếm phách.":"Chọn từng vị trí để nghe lại và kiểm tra số đo."}</p>
      <div className="tools">{reply.findings.map(m=><button type="button" key={m.id} aria-pressed={selected===m.id}
        onClick={()=>{controller.current?.abort();wait(false);say("");explain("");showWhy(undefined);manual(true);select(m.id)}}>Ô {m.bar}{kind==="voices"?" · bè "+m.id.slice(-1):""} · {
          intentChanged?"Xem số đo":m.direction==="farther"?"Lệch hơn":m.direction==="closer"?"Gần hơn":(m.b??m.a)===0?"Khớp":"Kiểm tra"}</button>)}</div>
      {here&&<p>{here}</p>}
      <h3>Ô {row.bar} · A {row.a}{row.b!==null?" → B "+row.b:""} {row.unit}</h3>
      <details className="numbers"><summary>Đối chiếu số đo MIDI · PPQ 480</summary>
        {row.detail.split(" B · ").map((line,i)=><p key={i}>{i?"B · ":""}{line}</p>)}
      </details>
      <CoachPlayer key={reply.revision+selected} clips={region.clips} range={[0,2]} say={say}/>
      <p>{row.check}</p>
      {changed.length>0&&<small>{changed.length} vị trí thay đổi. Kiểm tra cả những ô lệch hơn.</small>}
      {!intentChanged&&<p>{reply.limit}</p>}
      {b&&<section className="practice12">
        <h3>Giữ A hay chọn B?</h3>
        <p>{kind==="voices"?"Nghe qua chỗ nối hai ô. Nếu bè trên mất hướng hoặc nốt cọ có chủ ý biến mất, hãy giữ A.":
          kind==="hats"?"Gõ theo phách rồi nghe lại cùng ô. Nếu B đều hơn nhưng mất độ nhún bạn muốn, hãy giữ A.":
          "Cân mức nghe trước khi so. Nếu chỉ thấy B lớn hơn, giữ A rồi thử ngân câu hook khi đã tắt nhạc."}</p>
        <p>Một vị trí khớp đích chưa nói lên toàn bài. Hãy lưu số đo nếu muốn xem lại trước khi bắt đầu lượt mới.</p>
        {!independent&&<button type="button" disabled={busy} onClick={()=>{
          window.dispatchEvent(new Event("stopcoach"));
          retry(undefined);setA(undefined);setB(undefined);setReply(undefined);showWhy(undefined);
          manual(false);explain("");select("");confirm(false);say("");setIndependent(true);
        }}>Tự làm lại không xem mẫu</button>}
      </section>}
    </section>}
  </>;
}
