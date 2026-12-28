import {useEffect,useRef,useState} from "react";
import type {Archive,Command13,Report75,View13} from "./models";
import {saveBlob} from "./song";

const path="/api/v1/practice-memory";
const labels={voices:"Dẫn bè",hats:"Đúng phách",hook:"Mốc vào hook",dynamics:"Lực đánh",timing:"Thời điểm vào nốt",kickbass:"Kick và bass",balance:"Cân bằng mono",structure:"Mật độ hai ô"};
const modes={independent:"Tự làm · tự khai",guided:"Có hướng dẫn",sample:"Trùng mẫu",imported:"Nhập lại · chưa xác minh",expressive:"Khác biệt có chủ ý"};
export type Reflection={skill:"voices"|"hook"|"dynamics";practice:"manual"|"wav"|"midi";nonce:string};
type Props={reflection?:Reflection;profile:string;report?:Report75;a?:File;b?:File;independent:boolean;swing:boolean;locked:boolean};
const stamp=(value:number)=>new Date(value).toLocaleString("vi");
export function PracticeMemory({reflection,profile,report,a,b,independent,swing,locked}:Props){
  const [owner,identify]=useState("");
  const [data,set]=useState<View13>();
  const [message,say]=useState("");
  const [busy,wait]=useState(false);
  const [solo,declareSolo]=useState(false);
  const [intentional,mark]=useState(false);
  const [remove,ask]=useState(false);
  const [open,toggle]=useState(false);
  const controller=useRef<AbortController|null>(null);
  const book=data?.book, plan=data?.plan;
  const entries=book?.attempts??[];
  useEffect(()=>{
    if(!open||!profile.trim()||!crypto.subtle)return;
    let active=true;
    crypto.subtle.digest("SHA-256",new TextEncoder().encode("practice13/"+profile.trim().normalize("NFC").toLowerCase())).then(raw=>{
      if(!active)return;
      const id=Array.from(new Uint8Array(raw),v=>v.toString(16).padStart(2,"0")).join("");
      identify(id);
      void send({action:"read"},id);
    });
    return ()=>{active=false;controller.current?.abort()};
    // The component is keyed by profile. Load a fresh copy whenever the drawer opens.
  },[open,profile]);
  async function send(command:Omit<Command13,"owner">|"record"|File,id=owner){
    controller.current?.abort();
    const abort=new AbortController();
    controller.current=abort;
    wait(true);say("");ask(false);
    try{
      let url=path;
      let body:BodyInit;
      const headers:Record<string,string>={"x-classroom":"1"};
      if(command instanceof File){
        if(!plan||!book?.saving)return;
        const audio=plan.skill==="balance";
        if(!command.size||command.size>(audio?33554432:524288)||!(audio?/\.wav$/i:/\.midi?$/i).test(command.name)){
          say("Hãy kiểm tra định dạng và kích thước.");return
        }
        url+="/drill/"+plan.skill+"?solo="+solo;
        headers["x-owner"]=id;headers["x-version"]=book.token??"";
        body=command;
      }else if(command==="record"){
        if(!a||!report||locked)return;
        url+="/"+report.kind+"?size="+a.size+"&revision="+report.revision+"&independent="+independent+"&expressive="+(swing||intentional);
        headers["x-owner"]=id;headers["x-version"]=book?.token??"";
        body=b?new Blob([a,b]):a;
      }else{
        headers["content-type"]="application/json";
        body=JSON.stringify({...command,owner:id,token:book?.token??""});
      }
      const res=await fetch(url,{method:"POST",headers,body,signal:abort.signal});
      if(abort.signal.aborted)return;
      if(!res.ok){
        if(res.status===422&&command instanceof File){say("Chưa ghi. Kiểm tra kênh, đầu nốt và yêu cầu bài tập.");return}
        set(undefined);
        say(res.status===409?"Sổ hoặc bản đo đã đổi. Tải lại trước khi lưu.":"Kiểm tra định dạng và chủ hồ sơ.");
        return;
      }
      const next:View13=await res.json();
      if(abort.signal.aborted)return;
      set(next);
      declareSolo(false);
      if(command==="record"||command instanceof File)say(next.book.token===book?.token?"Đã có lượt này.":"Đã lưu số đo trên máy.");
      else if(command.action==="reflect")say(next.book.token===book?.token?"Đã có lượt này.":"Đã ghi tự nhận xét. Chưa đánh giá thành thạo.")
      else if(command.action==="erase")say("Đã xóa sổ trên máy.");
    }catch{if(!abort.signal.aborted){set(undefined);say("Chưa kết nối được sổ luyện tập.")}}
    finally{if(controller.current===abort)wait(false)}
  }
  async function restore(file:File){
    try{
      if(file.size>1024*1024)throw Error();
      const backup:Archive=JSON.parse(await file.text());
      await send({action:"restore",backup});
    }catch{say("Bản sao không hợp lệ.")}
  }
  function exportBook(){
    if(!book)return;
    const {version,owner,preference,attempts}=book;
    saveBlob(new Blob([JSON.stringify({version,owner,preference,attempts})],{type:"application/json"}),"so-luyen-tap.json");
  }
  if(independent&&!report)return null;
  return <details className="memory13" onToggle={e=>{toggle(e.currentTarget.open);if(!e.currentTarget.open){set(undefined);ask(false);say("")}}}>
    <summary>Sổ luyện tập trên máy · {profile}</summary>
    {open&&<>
      <small>Chỉ lưu khi bạn chọn ghi lượt. Sổ riêng này không lưu MIDI hay gửi dữ liệu cho Gemini. Dùng tên hồ sơ riêng trên máy dùng chung.</small>
      <div className="tools">
        <button type="button" disabled={busy||!owner} onClick={()=>void send({action:"read"})}>Tải lại sổ</button>
        {book&&<button type="button" disabled={busy} onClick={()=>void send({action:book.saving?"stop":"start"})}>{book.saving?"Tắt lưu sổ":"Bật lưu sổ"}</button>}
      </div>
      {book?.saving&&<>
        <label><input type="checkbox" disabled={busy} checked={!!book.personalize} onChange={e=>{const checked=e.target.checked;set({book:{...book,personalize:checked},plan:null});void send({action:checked?"suggest":"pause"})}}/> Gợi ý theo sổ luyện tập</label>
        <label>Mục tiêu tự chọn
          <select value={book.preference??""} disabled={busy} onChange={e=>void send({action:"choose",skill:(e.target.value||null) as Command13["skill"]})}>
            <option value="">Theo lượt tự làm</option>
            {Object.entries(labels).map(([k,v])=><option key={k} value={k}>{v}</option>)}
          </select>
        </label>
        {plan&&<section>
          <strong>{labels[plan.skill]} · {plan.independent} lượt tự làm khác nhau</strong>
          <p>{plan.exercise}</p><p>{plan.check}</p>
          <details><summary>Em làm rồi mà chưa đạt</summary>
            <p>Solo phần đang tập, đếm phách rồi bật lại nền. So cùng một ô trước và sau khi thay đúng một yếu tố.</p>
            <p>{plan.skill==="balance"?"Mở bản xuất stereo và kiểm từng kênh trước khi gộp mono.":plan.skill==="dynamics"?"Kiểm nốt và kênh MIDI. Nếu cột lực đổi mà tai không nghe khác, thử nhạc cụ có phản ứng với lực đánh.":"Kiểm đúng kênh, PPQ và mốc đầu ô khi xuất MIDI. Nếu là độ nhún có chủ ý, giữ bản gốc."}</p>
          </details>
          <small>{plan.reason} Kết quả chỉ áp dụng cho bài này.</small>
          <p>{plan.transfer?"Đã vận dụng lại đúng tiêu chí trên đầu vào khác.":"Chưa đủ dữ liệu để xác nhận vận dụng lại."}</p>
          {plan.missed.map(t=><p key={t}>Lỡ mốc 48 giờ · {stamp(t)}</p>)}
          {["timing","dynamics","kickbass","balance","structure"].includes(plan.skill)&&<>
            <label><input type="checkbox" disabled={busy} checked={solo} onChange={e=>declareSolo(e.target.checked)}/> Tôi tự làm trên một đoạn mới</label>
            <label>Đo và ghi vào sổ · {plan.skill==="balance"?"WAV stereo":"MIDI riêng"}
              <input type="file" disabled={busy} accept={plan.skill==="balance"?".wav":".mid,.midi"} onChange={e=>{
                const f=e.target.files?.[0];e.target.value="";if(f)void send(f)
              }}/>
            </label>
          </>}
          {entries.filter(e=>e.kind===plan.skill).slice(-1).map(e=><p key={e.fingerprint}>
            Gần nhất · {stamp(e.at)} · {modes[e.mode]} · {e.value} {e.unit} · {e.confidence==="unverified"?"Chưa xác minh":e.code==="match"?"Khớp tiêu chí":e.code==="different"?"Còn khác mục tiêu":"Chỉ mô tả"}
          </p>)}
          {plan.due.map(t=><p key={t}>{Date.now()>=t?"Đến hạn ôn":"Hẹn ôn"} · {stamp(t)}</p>)}
          <button type="button" disabled={busy} onClick={()=>void send({action:"skip"})}>Bỏ qua trong 24 giờ</button>
        </section>}
        {!plan&&book.personalize&&<button type="button" disabled={busy} onClick={()=>void send({action:"suggest"})}>Xem lại đề xuất</button>}
        {reflection&&<button type="button" disabled={busy} onClick={()=>void send({action:"reflect",...reflection})}>
          Ghi lượt A/B/C vào sổ · {profile}
        </button>}
        {report&&a&&<div className="tools">
          <label><input type="checkbox" checked={intentional||swing} disabled={busy||swing} onChange={e=>mark(e.target.checked)}/> Khác biệt có chủ ý</label>
          <button type="button" disabled={busy||locked} onClick={()=>void send("record")}>Ghi lượt {b?"B":"A"} vào sổ</button>
        </div>}
        <label>Nhập bản sao cùng hồ sơ · chỉ để tham khảo
          <input type="file" accept=".json" disabled={busy} onChange={e=>{const file=e.target.files?.[0];e.target.value="";if(file)void restore(file)}}/>
        </label>
      </>}
      {book?.token&&<>
        <details>
          <summary>Xem và quản lý {entries.length} lượt</summary>
          {(["voices","dynamics","hook"] as const).map(skill=>{
            const rows=entries.filter(e=>e.finding.startsWith("studio-")&&e.kind===skill&&e.mode==="guided");
            if(!rows.length)return null;
            const start=rows[0].at;
            return <p key={skill}>Tự nhận xét · {labels[skill]} · chưa chấm kỹ năng
              {!rows.some(e=>e.review==="48h")&&<span> · {Date.now()>=start+7*86400000?"Đã lỡ":"Ôn"} 48 giờ · {stamp(start+2*86400000)}</span>}
              {!rows.some(e=>e.review==="7d")&&<span> · Ôn 7 ngày · {stamp(start+7*86400000)}</span>}
            </p>
          })}
          {entries.slice().reverse().map(r=><p key={r.fingerprint}>{stamp(r.at)} · {labels[r.kind]} · {modes[r.mode]} · {r.review==="new"?"Lượt mới":r.review==="48h"?"Ôn 48 giờ":"Ôn 7 ngày"} · {r.finding} · {r.value} {r.unit}</p>)}
          <div className="tools">
            <button type="button" disabled={busy} onClick={exportBook}>Xuất bản sao sổ</button>
            {Array.from(new Set([...entries.map(r=>r.kind),...(book.preference?[book.preference]:[])])).map(skill=>
              <button type="button" disabled={busy} key={skill} onClick={()=>void send({action:"forget",skill})}>Quên kỹ năng · {labels[skill]}</button>)}
            <button type="button" disabled={busy} onClick={()=>ask(true)}>Xóa sổ hồ sơ</button>
            {remove&&<><button type="button" disabled={busy} onClick={()=>void send({action:"erase"})}>Xác nhận xóa sổ</button><button type="button" onClick={()=>ask(false)}>Giữ lại</button></>}
          </div>
        </details>
      </>}
      <span aria-live="polite">{busy?"Đang cập nhật sổ…":message}</span>
    </>}
  </details>;
}


export function CoachBook14({reflection}:{reflection?:Reflection}){
  const [profile,set]=useState("");
  return <details className="memory13" onToggle={e=>{if(!e.currentTarget.open)set("")}}>
    <summary>{reflection?"Lưu lượt tự nhận xét vào sổ trên máy":"Chọn bài tiếp theo từ sổ trên máy"}</summary>
    <label>Tên hồ sơ kèm mã nếu có<input value={profile} maxLength={48} onChange={e=>set(e.target.value)}/></label>
    {!!profile.trim()&&<PracticeMemory reflection={reflection} key={profile} profile={profile} independent={false} swing={false} locked={false}/>}
  </details>;
}
