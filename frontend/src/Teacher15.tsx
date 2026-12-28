import {useEffect,useRef,useState} from "react";
import "./teacher15.css";

type Status={configured:boolean;active:boolean;simulation:boolean;scope:string;epoch:string;expires:number;
  remaining:number;estimate:number;held:number;spent:number;model:string};
export type Ticket=import("./models").TeacherTicket15;
type Answer={audit:{provider:string;reason:string;ms:number;held?:boolean;usd?:number;id:string;revision:string};
  lesson?:{explanation:string;hypothesis:string;exercise:string;self_check:string;follow_up:string;uncertainty:string}};
const errors:Record<string,string>={
  missing_key:"Chưa cấu hình khóa Gemini trên máy.",budget:"Đã hết lượt hoặc chạm hạn mức tháng.",
  consent:"Quyền đã hết hạn hoặc đã thu hồi.",duplicate:"Đã gửi lượt này.",
  timeout:"Quá thời gian, khoản dự phòng được giữ để đối soát.",network:"Mất kết nối.",
  http_401:"Khóa chưa hợp lệ.",http_403:"Không đủ quyền cho model.",http_404:"Model không khả dụng.",
  http_429:"Đã chạm hạn ngạch.",format:"Lời giảng chưa khớp dữ kiện hoặc sai định dạng.",
  model:"Phiên bản model chưa đúng.",revoked:"Nguồn không còn hiệu lực.",refused:"Model từ chối trả lời.",
  stale:"Lượt đã cũ.",cancelled:"Đã hủy.",disabled:"Đã tắt kết nối.",
};
async function call<T>(route:string,data?:object,signal?:AbortSignal):Promise<T>{
  const r=await fetch("/api/v1/teacher15"+route,{method:data?"POST":"GET",signal,
    headers:{"x-classroom":"1","content-type":"application/json"},body:data?JSON.stringify(data):undefined});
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

export function Tutor({ticket}:{ticket?:Ticket|null}){
  const [s,set]=useState<Status>(),[msg,say]=useState(""),[result,show]=useState<Answer>();
  const [draft,preview]=useState(ticket),[busy,wait]=useState(false);
  const pending=useRef<AbortController|null>(null);
  useEffect(()=>{
    const c=new AbortController();
    call<Status>("",undefined,c.signal).then(set).catch(()=>{if(!c.signal.aborted)say("Không đọc được hạn mức.")});
    return ()=>{c.abort();pending.current?.abort()};
  },[]);
  if(!draft)return <small>Trả lời trên máy · lượt này thiếu căn cứ chia sẻ hoặc cần giữ riêng.</small>;
  const p=draft.preview,id=draft.id;
  async function submit(){
    if(!s||pending.current)return;
    const c=new AbortController();pending.current=c;wait(true);say("Đang dùng Gemini…");
    try{
      const g=s.active?s:await call<Status>("/grant",{scope:"daily",operation:"approve"},c.signal);
      if(c.signal.aborted)return;
      const a=await call<Answer>("/send",{epoch:g.epoch,id},c.signal);
      if(c.signal.aborted||a.audit.id!==id||a.audit.revision!==p.revision)return;
      const balance=await call<Status>("",undefined,c.signal).catch(()=>undefined);
      if(c.signal.aborted)return;
      set(balance);show(a);window.dispatchEvent(new Event("teacher15:usage"));
      const reason=a.audit.reason;
      say(a.lesson?"":"Đã chuyển về ngoại tuyến · "+(errors[reason]??(reason.startsWith("http_5")?"Máy chủ Gemini đang lỗi.":"Chưa xác minh được lời giảng.")));
    }catch{if(!c.signal.aborted)say("Đã chuyển về ngoại tuyến · mất kết nối hoặc lượt đã hết hạn. Kiểm tra chi phí trước khi hỏi mới.")}
    finally{if(pending.current===c){pending.current=null;wait(false)}}
  }
  async function simpler(){
    try{
      const next=await call<Ticket>("/follow",{id});
      preview(next);show(undefined);say("");
    }catch{say("Hãy đo hoặc hỏi lại để làm mới bằng chứng.")}
  }
  const a=result?.lesson;
  return <div className="tutor15">
    {!result&&<>
      <strong>{p.follow?"Giải thích dễ hơn · cùng dữ kiện":"Trả lời trên máy · mời Gemini giảng thêm"}</strong>
      <p>{p.facts.join(" · ")}</p>
      <details><summary>Xem dữ liệu gửi Google</summary>
        <p>{p.intent} · {p.level} · {p.goal} · {p.style} · {p.confidence} · {p.follow}</p>
        <p>{p.steps.map((v,i)=>p.actions[i]+" · "+v).join(" / ")}</p>
        <p>{p.constraints.join(" · ")} · {p.ids.join(", ")} · mã lượt {p.revision}</p>
        <small>Không gửi câu gốc, tệp hoặc sổ học. Nội dung ở gói miễn phí có thể được Google dùng để cải thiện dịch vụ.</small>
      </details>
      {s&&<small>{s.active?s.remaining+" lượt còn lại · hết hạn "+new Date(s.expires*1000).toLocaleString("vi-VN"):"Tối đa 6 lượt trong 24 giờ · trần 0,10 USD"} · dự phòng {s.estimate.toFixed(6)} USD mỗi lượt, chịu hạn mức tháng.</small>}
      {!p.follow&&!busy&&<button type="button" onClick={()=>void simpler()}>Em vẫn chưa nghe ra, giải thích dễ hơn</button>}
      {busy?<button type="button" onClick={()=>{pending.current?.abort();pending.current=null;wait(false);say("Đã dừng chờ. Lượt đã gửi có thể tính phí.")}}>Hủy gửi</button>:
        s&&(s.configured||s.simulation)?<button className="cta" type="button" disabled={!!msg||s.active&&!s.remaining||!s.active&&s.scope==="matrix"} onClick={()=>void submit()}>
          {s.active?"Xác nhận gửi Gemini":"Duyệt dùng hằng ngày và gửi"}</button>:<small>Chưa có khóa · tiếp tục học trên máy.</small>}
    </>}
    {a&&<section className="lesson15" data-request={id}>
      <strong>{result.audit.provider==="gemini"?"Gemini đã trả lời":"Mô phỏng · chưa gọi Gemini"}</strong>
      <p>{a.explanation}</p><p>{a.hypothesis}</p><b>Thử trên bản sao</b><p>{a.exercise}</p>
      <p>{a.self_check} {a.follow_up}</p><small>{a.uncertainty} · Căn cứ {p.ids.join(", ")} · thao tác và số đo từ máy</small>
      {!p.follow&&<button type="button" onClick={()=>void simpler()}>Em vẫn chưa nghe ra, giải thích dễ hơn</button>}
    </section>}
    {result&&<small>{result.audit.ms} ms · {result.audit.held?"Đang giữ dự phòng":"Ước tính "+(result.audit.usd??0).toFixed(6)+" USD"} · {s?"còn "+s.remaining+" lượt":"chưa cập nhật được số lượt"}</small>}
    <span role="status">{msg}</span>
  </div>;
}
