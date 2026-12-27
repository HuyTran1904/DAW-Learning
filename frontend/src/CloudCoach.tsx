import { useEffect, useRef, useState } from "react";

export type Settings = {
  provider: "offline"|"ollama"|"gemini";
  limit:number; measured:number; held:number; available:number; spent:number; estimate:number; pending:number; warning:boolean;
  configured:boolean; model:string; epoch:string;
};
import type {Audit, Source, Step, TeachingPlan as Lesson} from "./models";
const headers={"x-classroom":"1","content-type":"application/json"};
const endpoint="/api/v1/coach-settings";

export function useProvider(){
  const [settings,set]=useState<Settings>();
  useEffect(()=>{
    const c=new AbortController();
    fetch(endpoint,{signal:c.signal}).then(async r=>{
      if(r.ok)set(await r.json());
    }).catch(()=>{});
    return ()=>c.abort();
  },[]);
  return settings;
}

export function action(s: Settings | undefined){
  if(s?.provider==="gemini") return {id:crypto.randomUUID(),epoch:s.epoch};
}

export function Receipt({audit:a}:{audit:Audit}){
  const reason:Record<string,string>={
    missing_key:"Backend chưa có khóa.",budget:"Đã chạm hạn mức tháng.",
    privacy:"Nội dung riêng tư hoặc quá dài.",timeout:"Quá thời gian.",
    cancelled:"Đã hủy.",stale:"Cài đặt đã thay đổi.",busy:"Đang có lượt xử lý.",
    consent:"Kiểm tra lại lựa chọn trong Hồ sơ.",network:"Mất kết nối.",
    http_429:"Hết hạn ngạch hoặc gửi quá nhanh.",http_403:"Chưa có quyền truy cập.",
    http_404:"Model chưa khả dụng.",http_401:"Khóa chưa hợp lệ.",
    duplicate:"Yêu cầu đã gửi.",restricted:"Giữ lượt này trên máy.",
    revoked:"Nguồn đã thay đổi. Hãy kiểm tra lại.",model:"Phản hồi đến từ model khác.",
    invalid:"Đã loại phản hồi sai định dạng hoặc không khớp căn cứ.",
    unverified:"Thiếu dữ liệu xác minh.",invalid_key:"Định dạng khóa không hợp lệ.",
    unavailable:"Không mở được dữ liệu trên máy.",disabled:"Kết nối bị tắt.",
  };
  return <details className="inference">
    <summary>{a.status==="applied"?(a.applied?.includes("intent")?"Gemini chọn trọng tâm, giả thuyết và cách tự kiểm":"Gemini chọn cách luyện và câu tự kiểm"):a.status==="simulated"?"Mô phỏng":
      "Ngoại tuyến · "+(reason[a.reason??""]||"Không xác minh được phản hồi.")}</summary>
    {a.status==="applied"&&<small>Ứng dụng đã đối chiếu trường sử dụng. Chưa có giáo viên thẩm định.</small>}
    <p>{a.received||a.requested} · {a.calls} lượt · {a.elapsed_ms} ms · {a.input_tokens} token vào · {a.output_tokens} ra · {a.thoughts} suy luận</p>
    <p>{a.held?"Đang dự phòng":"Ước tính"} {(a.usd??0).toFixed(6)} USD · {a.reason}</p>
    {a.applied?.length?<p>Đã dùng · {a.applied.join(", ")}</p>:null}
    <code style={{overflowWrap:"anywhere"}}>{a.request_id} {a.revision}</code>
  </details>
}

export function CoachSettings(){
  const initial=useProvider();
  const [s,set]=useState<Settings>();
  const [msg,say]=useState("");
  const [audit,show]=useState<Audit>();
  const [busy,wait]=useState(false);
  const current=useRef<AbortController|null>(null);
  useEffect(()=>{set(initial)},[initial]);
  useEffect(()=>()=>current.current?.abort(),[]);
  if(!s)return null;
  async function apply(data:Settings,probe=false){
    if(current.current)return;
    const c=new AbortController();
    current.current=c;
    wait(true);show(undefined);say(probe?"Đang kiểm tra…":"Đang lưu…");
    try{
      const response=await fetch(probe?"/api/v1/coach-check":endpoint,{method:"POST",headers,signal:c.signal,
        body:JSON.stringify(probe?action(data):{provider:data.provider,limit:data.limit,consent:data.provider==="gemini"})});
      if(!response.ok)throw Error();
      if(probe){
        const result:Audit=await response.json();
        if(!c.signal.aborted)show(result);
        const fresh=await fetch(endpoint,{signal:c.signal});
        if(fresh.ok)set(await fresh.json());
      }else set(await response.json());
      say(probe?"":"Đã lưu cài đặt Coach.");
    }catch{say(c.signal.aborted?"Đã hủy. Có thể vẫn tính phí nếu yêu cầu đã gửi.":"Chưa xử lý được. Kiểm tra máy chủ và thử lại.")}
    finally{current.current=null;wait(false)}
  }
  return <section className="cloudSettings">
    <h2>Cài đặt Coach</h2>
    <p>Âm thanh, MIDI và sổ học ở lại máy. Nếu chọn Gemini, Google sẽ nhận câu hỏi đã lọc, mục tiêu, trình độ, trích đoạn và số đo cần thiết khi bạn gửi. Tránh nhập thông tin riêng tư.</p>
    <p>{s.model} · dự phòng tối đa {s.estimate} USD mỗi lượt theo giá chuẩn. {s.configured?"Máy chủ trên PC đã có khóa.":"Máy chủ trên PC chưa có khóa."}</p>
    <div className="tools">{(["offline","ollama","gemini"] as const).map((provider,i)=>
      <button key={provider} disabled={busy} aria-pressed={provider===s.provider}
        onClick={()=>void apply({...s,provider})}>{["Ngoại tuyến","Ollama","Đồng ý dùng Gemini"][i]}</button>)}</div>
    <p>{s.limit<s.spent+s.estimate?<strong>Không đủ hạn mức cho lượt mới. Bạn vẫn có thể học ngoại tuyến. </strong>:
        s.warning && <strong>Đã dùng từ 80% hạn mức. </strong>}Theo usage {s.measured.toFixed(5)} USD · đang giữ {s.held.toFixed(5)} USD ({s.pending} lượt) · còn {s.available.toFixed(5)} USD tháng này. Ước tính riêng của ứng dụng có thể khác hóa đơn Google.</p>
    <div className="tools">
      <label>Hạn mức USD/tháng <input type="number" min="0" max="100" step="0.01" value={s.limit}
        disabled={busy} onChange={e=>set({...s,limit:Number(e.target.value)})}/></label>
      <button disabled={busy} onClick={()=>void apply(s)}>Lưu hạn mức</button>
      {s.provider==="gemini"&&<button disabled={busy} onClick={()=>void apply(s,true)}>Kiểm tra Gemini</button>}
      {busy&&<button onClick={()=>current.current?.abort()}>Hủy yêu cầu</button>}
    </div>
    <small>Kiểm tra gửi một câu thử cố định, có thể tính phí. Chọn Ngoại tuyến để tắt.</small>
    <p aria-live="polite">{msg}</p>
    {audit&&<Receipt audit={audit}/>}
  </section>
}

export function Teaching({lesson:l}:{lesson:Lesson}){
  return <section className={"atelierEvidenceBox"+(l.frame13?" teaching13":"")}>
    <h3>{l.direct}</h3>
    {l.frame13 && <div className="lessonGoal">Mục tiêu · {l.frame13.goal}</div>}
    <p><strong>Thử trước · </strong>{l.action}</p>
    <p><strong>Tự kiểm · </strong>{l.check}</p>
    {l.frame13?.version==="pc-14.0" ? <div className="lessonContext">
      <p>{l.frame13.preserve}</p>
      <details><summary>Tại sao?</summary><p>{l.frame13.explanation}</p></details>
      <details><summary>Giải thích sâu hơn</summary>
        {l.claims.map(c=><p key={c.evidence_ids[0]}>{c.text}</p>)}
        <small>{l.frame13.uncertainty}</small>
      </details>
      <details><summary>Em vẫn chưa nghe ra</summary>
        <p>Khoanh vùng ngắn hơn. Đảo thứ tự nghe rồi tự mô tả khác biệt trước khi xem lại số đo.</p>
        <p>{l.frame13.transfer}</p>
      </details>
    </div> : l.frame13 && <div className="lessonContext">
      <p>{l.frame13.preserve}</p><p>{l.frame13.explanation}</p>
      <small>Máy giữ số đo, giới hạn và thao tác. Trọng tâm được chọn · {l.frame13.intent}</small>
    </div>}
    {!!l.hypothesis&&<p>Giả thuyết · {l.hypothesis}</p>}
    {!!l.limit&&<small>{l.limit}</small>}
    {!!l.followup&&<p>{l.followup}</p>}
    {l.claims.length?<details><summary>Căn cứ</summary>{l.claims.map((c,i)=>
      <p key={i}>{c.kind==="measured"?"Số đo":"Ghi chú"} · {c.text}</p>)}</details>:
      <small>Kiến thức chung, chưa đối chiếu với nguồn.</small>}
  </section>
}

export function coachHeaders(s?:Settings):Record<string,string>{
  return s?.provider==="gemini"?{"x-coach-action":JSON.stringify(action(s))}:{};
}

type EvidenceTrail={trace12?:Step[]; sources12?:Source[]; limit?:string; advice?:string};

export function EvidenceDetails({steps,sources,limit,check}:{steps?:Step[];sources?:Source[];limit?:string;check?:string}){
  if(!steps?.length&&!sources?.length)return null;
  const labels={chapter:"Tra chương",graph:"Bổ sung qua sơ đồ kiến thức",refine:"Tra lại đúng mục",
    verify:"Đối chiếu nguồn",finding:"Đọc số đo của bản nộp"};
  return <details className="evidenceSteps">
    <summary>Vì sao Coach gợi ý bước này?</summary>
    <ol>{steps?.map((step,i)=><li key={i}>
      {labels[step.tool]} · {step.covered}/{step.total} ý có nguồn
      {step.reason==="task_mismatch"?" · Đã bỏ nguồn không đúng thao tác":""}
      {step.next==="expand"?" · Cần tìm thêm căn cứ":""}
      <small> · {step.ms} ms</small>
      {step.ids.length>0&&<small> · {step.ids.join(", ")}</small>}
    </li>)}</ol>
    {sources?.map(s=><p key={s.id}><strong>{s.section}</strong> · {s.note}</p>)}
    {limit&&<p>{limit}</p>}
    {check&&<p>{check}</p>}
  </details>;
}

export function ReviewTeaching({report}:{report:EvidenceTrail & {cloud?:Audit|null;lesson11?:Lesson|null}}){
  return <>{report.cloud&&<Receipt audit={report.cloud}/>}
    {report.lesson11&&<Teaching lesson={report.lesson11}/>}
    <EvidenceDetails steps={report.trace12} sources={report.sources12} limit={report.limit} check="Lặp cùng ô ở cùng tốc độ. Nghe A rồi B, đối chiếu vị trí với số đo bên dưới."/></>;
}
