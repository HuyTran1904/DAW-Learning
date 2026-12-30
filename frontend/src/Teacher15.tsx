import {useEffect,useLayoutEffect,useRef,useState} from "react";
import "./teacher15.css";

type Status={configured:boolean;active:boolean;simulation:boolean;scope:string;epoch:string;expires:number;
  remaining:number;estimate:number;held:number;spent:number;model:string};
export type Ticket=import("./models").TeacherTicket15;
type Answer={audit:{provider:string;reason:string;gate?:string;category?:string;ms:number;held?:boolean;usd?:number;id:string;revision:string};
  lesson?:{explanation:string;hypothesis:string;exercise:string;self_check:string;follow_up:string;uncertainty:string}};
const errors:Record<string,string>={
  missing_key:"Chưa cấu hình khóa Gemini trên máy.",budget:"Đã hết lượt hoặc chạm hạn mức tháng.",
  consent:"Quyền đã hết hạn hoặc đã thu hồi.",duplicate:"Đã gửi lượt này.",
  timeout:"Quá thời gian, khoản dự phòng được giữ để đối soát.",network:"Mất kết nối.",
  http_401:"Khóa chưa hợp lệ.",http_403:"Không đủ quyền cho model.",http_404:"Model không khả dụng.",
  http_429:"Đã chạm hạn ngạch.",format:"Lời giảng chưa khớp dữ kiện hoặc sai định dạng.",
  model:"Phiên bản model chưa đúng.",revoked:"Nguồn không còn hiệu lực.",refused:"Model từ chối trả lời.",
  usage:"Chưa đối soát được số token. Giữ hướng dẫn trên máy và kiểm tra khoản dự phòng trước khi hỏi tiếp.",
  context:"Dữ kiện không khớp lượt trước. Hãy kiểm lại cặp A và B.",
  stale:"Lượt đã cũ.",cancelled:"Đã hủy.",disabled:"Đã tắt kết nối.",
};

export function scopeHint(basis:string,category?:string):string{
  if(category==="midi_audio")
    return "Vị trí nốt MIDI chưa cho biết âm sắc hay pha của âm thanh. Hãy gõ theo phách ở ô đã đo.";
  if(basis==="gain")
    return "Chưa xác minh được lời giảng. Hãy bật cân RMS, nghe cùng mốc rồi đảo thứ tự. Nghe giống nhau cũng là kết quả hợp lệ.";
  if(basis==="uncertain")
    return "Tín hiệu quá nhỏ để kết luận. Hãy xuất lại cùng đoạn ở mức đủ rõ rồi đo lại.";
  return "Chưa xác minh được lời giảng từ dữ kiện hiện có. Giữ hướng dẫn trên máy.";
}
// Each tab has separate question and file contexts. Never persist the tokens.
const contexts={project:crypto.randomUUID().replaceAll("-",""),chat:crypto.randomUUID().replaceAll("-",""),inspect:crypto.randomUUID().replaceAll("-","")};
export function studyHeader(source:keyof typeof contexts){
  return {"x-teacher15":"preview","x-study15":contexts[source]};
}
async function call<T>(route:string,data?:object,signal?:AbortSignal,owner?:string):Promise<T>{
  const r=await fetch("/api/v1/teacher15"+route,{method:data?"POST":"GET",signal,
    headers:{"x-classroom":"1",...(owner?{"x-study15":owner}:{}),"content-type":"application/json"},body:data?JSON.stringify(data):undefined});
  if(!r.ok)throw Error();
  return r.json();
}

export function TeacherControls({stop}:{stop:()=>void}){
  const [s,set]=useState<Status>(),[msg,say]=useState("");
  useEffect(()=>{
    const refresh=()=>{call<Status>("").then(set).catch(()=>{})};
    window.addEventListener("teacher15:usage",refresh);
    window.addEventListener("focus",refresh);
    return ()=>{window.removeEventListener("teacher15:usage",refresh);window.removeEventListener("focus",refresh)};
  },[]);
  useEffect(()=>{const c=new AbortController();
    call<Status>("",undefined,c.signal).then(set).catch(()=>{if(!c.signal.aborted)say("Chưa đọc được quyền.")});
    return ()=>c.abort();
  },[]);
  async function grant(scope:string,operation:string){
    try{
      const result=await call<Status>("/grant",{scope,operation});
      say(operation==="approve"?"Đã cấp riêng cho kiểm thử · "+result.remaining+" lượt.":"Đã thu hồi quyền.");
    }catch{say("Không thay đổi được quyền. Kiểm tra kết nối và khóa.")}
  }
  return <div className="teacherControls">
    <span>{s?s.simulation?"Chế độ mô phỏng":s.configured?s.model+" · đã có khóa":"Máy chưa có khóa Gemini":"Đang kiểm tra trên máy"}</span>
    <button type="button" onClick={stop}>Dừng gửi · về ngoại tuyến</button>
    {s?.scope==="daily"&&<details><summary>Quyền và chi phí</summary>
      <p>Học hằng ngày · {s.active?s.remaining+" lượt còn lại":"chưa bật"} · đã dùng ước tính {s.spent.toFixed(6)} USD · dự phòng {s.held.toFixed(6)} USD.</p>
      <p>Chỉ cho người kiểm thử G1–G6 · tối đa 6 lượt trong 24 giờ, tổng không quá 0,10 USD. Chỉ gửi ý định và số đo tổng hợp từ bộ thử. Không tự chạy khi cấp quyền.</p>
      <div className="tools"><button type="button" disabled={!s.configured} onClick={()=>void grant("matrix","approve")}>Duyệt riêng G1–G6</button>
        <button type="button" onClick={()=>void grant("matrix","stop")}>Thu hồi G1–G6</button></div>
    </details>}
    <span role="status">{msg}</span>
  </div>;
}

export async function stopDaily(){
  await call("/grant",{scope:"daily",operation:"stop"});
}

export function closeChat(chat:{current:string|null}){
  const id=chat.current;
  chat.current=null;
  if(id)void call("/close",{id},undefined,contexts.chat).catch(()=>{});
}

export function Tutor({ticket,chat}:{ticket?:Ticket|null;chat?:{current:string|null}}){
  const [s,set]=useState<Status>(),[msg,say]=useState(""),[result,show]=useState<Answer>();
  const [draft,preview]=useState(ticket),[busy,wait]=useState(false);
  const pending=useRef<AbortController|null>(null);
  const current=useRef(ticket?.id);
  const project=ticket?.preview.basis==="project"
  const owner=project?contexts.project:["MIDI","WAV"].includes(ticket?.preview.intent??"")?contexts.inspect:contexts.chat;
  const first=useRef<HTMLElement>(null);
  // Move focus on a successful follow-up commit, before the learner can
  // tab to a new control. A deferred callback can steal their next Enter.
  useLayoutEffect(()=>{
    if(draft?.id && draft.id!==ticket?.id)first.current?.focus();
  },[draft?.id,ticket?.id]);
  const mounted=useRef(false);
  useEffect(()=>{
    mounted.current=true;
    if(chat)chat.current=current.current??null;
    return ()=>{
      mounted.current=false;
      // StrictMode runs a synchronous setup/cleanup pair on mount.
      queueMicrotask(()=>{if(!chat&&!mounted.current&&current.current)
        void call("/close",{id:current.current},undefined,owner).catch(()=>{})});
    };
  },[owner,chat]);
  useEffect(()=>{
    const c=new AbortController();
    call<Status>("",undefined,c.signal).then(set).catch(()=>{if(!c.signal.aborted)say("Không đọc được hạn mức.")});
    return ()=>{c.abort();pending.current?.abort()};
  },[]);
  if(!draft)return <small>Trả lời trên máy · lượt này thiếu căn cứ chia sẻ hoặc cần giữ riêng.</small>;
  const p=draft.preview,id=draft.id;
  async function submit(){
    if(!s||pending.current||project&&!s.active&&!s.simulation)return;
    const c=new AbortController();pending.current=c;wait(true);say("Đang dùng Gemini…");
    try{
      const g=s.active?s:await call<Status>("/grant",{scope:"daily",operation:"approve"},c.signal);
      if(c.signal.aborted)return;
      const a=await call<Answer>("/send",{epoch:g.epoch,id},c.signal,owner);
      if(c.signal.aborted||a.audit.id!==id||a.audit.revision!==p.revision)return;
      const balance=await call<Status>("",undefined,c.signal).catch(()=>undefined);
      if(c.signal.aborted)return;
      set(balance);show(a);window.dispatchEvent(new Event("teacher15:usage"));
      const reason=a.audit.reason;
      const fallback=a.audit.gate==="scope"?scopeHint(p.basis,a.audit.category):
        a.audit.gate==="repeated"?"Lời giảng trùng với lượt trước. Giữ cách thử trên máy.":
        errors[reason]??(reason.startsWith("http_5")?"Máy chủ Gemini đang lỗi.":"Chưa xác minh được lời giảng.");
      say(a.lesson?"":"Đã chuyển về ngoại tuyến · "+fallback);
    }catch{if(!c.signal.aborted)say("Đã chuyển về ngoại tuyến · mất kết nối hoặc lượt đã hết hạn. Kiểm tra chi phí trước khi hỏi mới.")}
    finally{if(pending.current===c){pending.current=null;wait(false)}}
  }
  async function follow(choice:string){
    if(pending.current)return;
    const c=new AbortController();pending.current=c;wait(true);
    try{
      const next=await call<Ticket>("/follow",{id,choice},c.signal,owner);
      if(c.signal.aborted||next.preview.revision!==p.revision)return;
      current.current=next.id;
      if(chat)chat.current=next.id;
      preview(next);show(undefined);say("");
    }catch{if(!c.signal.aborted)say("Hãy đo hoặc hỏi lại để làm mới bằng chứng.")}
    finally{if(pending.current===c){pending.current=null;wait(false)}}
  }
  const targets=p.steps.filter(v=>v.startsWith("force ")).map(v=>v.split(" ")[1]);
  const more=!busy&&!msg&&p.reported.length<2&&<div className="follow15">
    {p.follow!=="easier"&&<button type="button" onClick={()=>void follow("easier")}>
      {p.goal==="selection"?"Giải thích cách bỏ chọn dễ hơn":"Em vẫn chưa nghe ra, giải thích dễ hơn"}
    </button>}
    {targets.length>=2&&!p.focus&&<button type="button" onClick={()=>void follow("second")}>Cái sau em vẫn chưa nghe ra</button>}
    {(p.focus||targets.length===1)&&!p.tried.length&&<button type="button" onClick={()=>void follow("masked")}>Em đã solo rồi, nghe chung vẫn bị chìm</button>}
    {["gain","pair"].includes(p.basis)&&!p.tried.length&&<button type="button" onClick={()=>void follow("reversed")}>Em đã đảo thứ tự, vẫn nghe giống nhau</button>}
  </div>;
  const hint=p.follow==="second"?"Nghe riêng "+p.focus+" trong một ô. Gõ theo từng tiếng, rồi mở cả nhịp và gõ lại cùng chỗ.":
    p.follow==="masked"?"Lần này giữ cả nhịp. Đổi qua lại giữa bản gốc và bản chỉ sửa lực "+(p.focus||targets[0])+". Gõ theo điểm vào. Nếu vẫn như cũ, kiểm tra nhạc cụ có phản ứng với lực đánh không.":
    p.follow==="reversed"?"Che nhãn, lặp một đoạn ngắn cùng mốc sau cân mức. Nếu vẫn giống nhau, ghi nhận điều đó. Không cần đoán bản hay hơn.":
    p.follow==="easier"&&p.goal==="selection"?"Đếm số nốt trước khi bỏ chọn. "+p.steps[0]+" Đếm lại. Chỉ vùng sáng biến mất.":
    p.follow==="easier"?(p.basis==="gain"?"Hình dung cùng một câu nói được phát to rồi nhỏ. Cân mức và nghe lại cùng từ đầu câu.":"Chỉ thử bước đầu trên bản sao rồi so lại đúng vị trí đó."):"";
  const a=result?.lesson;
  return <div className="tutor15">
    {!result&&<>
      <strong tabIndex={-1} ref={first}>{p.follow==="easier"?"Giải thích dễ hơn · cùng dữ kiện":p.follow?"Thử cách khác trên máy":"Trả lời trên máy · mời Gemini giảng thêm"}</strong>
      {hint&&<p className="hint15">{hint}</p>}
      {p.steps.filter(step=>step.startsWith("Tách riêng ")).map(step=>
        <p className="hint15" key={step}>{step}</p>)}
      <p>{p.facts.join(" · ")}</p>
      <details><summary>Xem dữ liệu gửi Google</summary>
        {project?<p>{p.intent} · {p.level} · {p.steps.join(" ")} · {p.follow?"Xin ví dụ dễ hơn":"Kèm mã lượt ngẫu nhiên và mã thao tác"}</p>:<pre>{JSON.stringify(p,null,2)}</pre>}
        <small>Không gửi câu gốc, tệp hoặc sổ học. Nội dung ở gói miễn phí có thể được Google dùng để cải thiện dịch vụ.</small>
      </details>
      {s&&<small>{s.active?s.remaining+" lượt còn lại · hết hạn "+new Date(s.expires*1000).toLocaleString("vi-VN"):"Tối đa 6 lượt trong 24 giờ · trần 0,10 USD"} · dự phòng {s.estimate.toFixed(6)} USD mỗi lượt, chịu hạn mức tháng.</small>}
      {more}
      {busy?<button type="button" onClick={()=>{pending.current?.abort();pending.current=null;wait(false);say("Đã dừng chờ. Lượt đã gửi có thể tính phí.")}}>Hủy gửi</button>:
        s&&project&&!s.active&&!s.simulation?<small>Chưa cấp quyền dùng hằng ngày. Giữ hướng dẫn trên máy.</small>:s&&(s.configured||s.simulation)?<button className="cta" type="button" disabled={!!msg||s.active&&!s.remaining||!s.active&&s.scope==="matrix"} onClick={()=>void submit()}>
          {s.active?"Xác nhận gửi Gemini":"Duyệt dùng hằng ngày và gửi"}</button>:<small>Chưa có khóa · tiếp tục học trên máy.</small>}
    </>}
    {result&&!a&&hint&&p.goal!=="selection"&&<p className="hint15">{hint}</p>}
    {result&&p.goal==="selection"&&<p className="hint15">{p.steps[0]}</p>}
    {a&&<section className="lesson15" data-request={id}>
      <strong>{result.audit.provider==="gemini"?"Gemini đã trả lời":"Mô phỏng · chưa gọi Gemini"}</strong>
      {p.intent==="sidechain"&&<p><b>Dữ kiện đã có</b> · {p.facts.join(" ")}</p>}
      <p>{a.explanation}</p>
      <p><b>Giả thuyết</b> · {a.hypothesis}</p>
      <b>Thử trên bản sao</b><p>{a.exercise}</p>
      <p><b>Tự kiểm</b> · {a.self_check} {a.follow_up}</p>
      <small>Giới hạn · {a.uncertainty} · Căn cứ {project?"Tình huống và kết quả tự báo":p.ids.join(", ")}</small>
      {more}
    </section>}
    {result&&<small>{result.audit.ms} ms · {result.audit.provider==="mock"?"Mô phỏng, không tính phí":result.audit.held?"Đang giữ dự phòng":"Ước tính "+(result.audit.usd??0).toFixed(6)+" USD"} · {s?"còn "+s.remaining+" lượt":"chưa cập nhật được số lượt"}</small>}
    <span role="status">{msg}</span>
  </div>;
}
