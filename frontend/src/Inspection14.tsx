import { useEffect, useRef, useState } from "react";
import { CoachPlayer } from "./CoachPlayer";
import type { CoachClip } from "./models";
import {Tutor,studyHeader,type Ticket} from "./Teacher15";
import "./inspection14.css";

type Reading={rate:number;channels:number;length:number;peak:number;at:number;rail:number;rms:number;
  mono:number;bands:Record<string,number|null>;hz:number;quiet:number;gaps:number[][];spread:number|null;halves:number[]};
type Note={bar:number;beat:number;tick:number;pitch:number;channel:number;offset:number;velocity:number;
  seconds:number;duration:number;ticks:number;sustain:number};
type Map14={ppq:number;notes:Note[];tempo:number[][];meter:number[][];voices:[number,number,number[]][];
  overlaps:number[];contacts:number[]|null;hook:Note|null};
type Result={teacher15?:Ticket;revision_b?:string;midi_b?:Map14;
  card?:{measured:string;action:string;limit:string;hypothesis:string;check:string;method:string;at:number;note?:number};source:string;midi?:Map14;rows:Reading[];clips:CoachClip[];
  pair?:{revision:string;delta:number;trim:number[];changes:number[];same_shape:boolean;uncertain?:boolean}};
const styles=["R&B","Pop R&B","Neo-Soul","Trap","Trap Soul","Pop","V-Pop","Ballad","Mix"];
const num=(v:number)=>v.toFixed(4);
function Notes({m,note}:{m:Map14;note?:number}){
  const n=m.notes[note??0];
  return <>
    <strong>{m.notes.length} nốt · {m.ppq} tick mỗi nốt đen</strong>
    <p>Ô {n.bar}, phách {n.beat} ({num(n.seconds)} s) · nốt {n.pitch} cách lưới 1/16 {n.offset} tick.
      Đây có phải độ nhún chủ ý? Solo cùng click, thử dịch riêng nốt này trên bản sao. Giữ bản gốc nếu mất nhịp nhún.</p>
    {m.hook&&<p>Đầu nốt đầu tiên trong ô hook đã chọn · {num(m.hook.seconds)} s, phách {m.hook.beat}.</p>}
    <p>{m.contacts===null?"Kênh nào là kick và bass? Điền ánh xạ rồi đo lại.":"Kick vào lúc bass đang giữ phím tại tick "+(m.contacts.join(", ")||"—")+". Chưa tính đuôi âm."}</p>
    <details><summary>Vị trí, lực và cách xếp bè</summary>
      <p>Tempo (tick → BPM) · {m.tempo.map(v=>v.join(" → ")).join(", ")}</p>
      <p>Nhịp · {m.meter.map(([t,a,b])=>t+" → "+a+"/"+b).join(", ")}</p>
      <p>Chồng cùng cao độ và kênh ở tick · {m.overlaps.join(", ")||"—"}</p>
      <p>Nốt cùng đầu (tick / kênh) · {m.voices.map(([t,c,p])=>t+" / "+c+" → "+p.join(" + ")).join(", ")||"—"}</p>
      <ol>{m.notes.map((x,i)=><li key={i}>Ô {x.bar} · phách {x.beat} · kênh {x.channel} · nốt {x.pitch} · lực {x.velocity} · {x.tick} tick ({num(x.seconds)} s) · lệch {x.offset} tick · dài {x.ticks} tick ({num(x.duration)} s) · pedal thêm {num(x.sustain)} s</li>)}</ol>
    </details>
  </>;
}
function Signals({r,stop,say}:{r:Result;stop?:()=>void;say:(s:string)=>void}){
  const p=r.pair, x=r.rows[0];
  return <>
    <CoachPlayer key={p?.revision||r.source} clips={r.clips} cue={r.card?.at} range={[0,x.length]} say={say} stop={stop}/>
    {p?<><strong>{p.uncertain?"Chưa đủ chắc chắn vì tín hiệu gần mức nhiễu lượng tử.":p.same_shape?"Hai dạng sóng trùng sau cân mức trong sai số đo. Chưa có bằng chứng tiến bộ.":"Nghe lại hai nửa sau khi cân RMS."}</strong>
      <p>B trừ A · {num(p.delta)} dB RMS gốc. Khi bật cân RMS, bù A {num(p.trim[0])} dB, B {num(p.trim[1])} dB.
      Mốc chia {num(Math.ceil(x.length*x.rate/2)/x.rate)} s. RMS tuyến tính nửa đầu thay đổi {num(p.changes[0])}, nửa sau {num(p.changes[1])}. To hơn chưa chắc tốt hơn.</p></>:
      <p>{x.rail?"Nghi chạm trần. Hạ gain trước khâu xuất trên bản sao và so lại. Nếu tiếng vỡ vẫn còn, kiểm tra từng tầng.":"Đỉnh mẫu còn dưới trần. Nghe lại quanh đỉnh rồi thử đúng một thay đổi trên bản sao."}</p>}
    {r.rows.map((v,i)=><details key={i} open>
      <summary>{r.clips[i].name.charAt(0)} · {v.channels===2?"Stereo":"Mono"} · {v.rate} Hz · {v.length.toFixed(3)} s · {(i?p?.revision:r.source)?.slice(0,10)}</summary>
      <p>Đỉnh mẫu {num(v.peak)} ở {num(v.at)} s · {v.rail} mẫu chạm trần · RMS {num(v.rms)} · gộp mono {num(v.mono)} (biên độ tuyến tính).</p>
      <details><summary>Phổ, khoảng lặng và độ động</summary>
        <p>Đỉnh phổ xấp xỉ {v.hz.toFixed(1)} Hz. Năng lượng · {Object.entries(v.bands).map(([k,w])=>k+" "+(w===null?"—":w.toFixed(1)+"%")).join(" · ")}</p>
        <p>Khung đủ 50 ms dưới −60 dBFS RMS · {num(v.quiet)} s {v.gaps.map(t=>"("+t.map(num).join("–")+" s)").join(", ")}.
          Biên độ dao động RMS giữa các khung còn lại · {v.spread===null?"—":num(v.spread)+" dB"}.</p>
      </details>
    </details>)}
    <small>Chỉ đo đoạn này. Chưa xác định nhạc cụ, plugin hay nguyên nhân che lấp. Bản nghe có thể cùng được hạ mức để tránh quá tải.</small>
  </>;
}

export function Inspection14({stop,teacher}:{stop?:()=>void;teacher?:boolean}){
  const [open,show]=useState(false);
  return <details className="inspection14" onToggle={e=>show(e.currentTarget.open)}>
    <summary>Đo trên máy · WAV A/B hoặc MIDI</summary>
    {open&&<Desk stop={stop} teacher={teacher}/>}
  </details>;
}
function Desk({stop,teacher}:{stop?:()=>void;teacher?:boolean}){
  const [prediction,predict]=useState("");
  const [previous,remember]=useState<string[]>([]);
  const [a,setA]=useState<File>(),[b,setB]=useState<File>(),[result,set]=useState<Result>();
  const [status,say]=useState(""),[busy,wait]=useState(false),[aligned,confirm]=useState(false);
  const [goal,aim]=useState("auto"),[role,assign]=useState("unknown");
  const [style,choose]=useState(""),[why,explain]=useState(""),[round,next]=useState(0);
  const pending=useRef<AbortController|null>(null);
  const ext=a?.name.split(".").pop()?.toLowerCase(), midi=ext==="mid"||ext==="midi";
  const mapping=useRef<HTMLDivElement>(null);
  useEffect(()=>()=>pending.current?.abort(),[]);
  function clear(){
    pending.current?.abort(); wait(false);say("");set(undefined);setB(undefined);confirm(false);explain("");
  }
  async function run(){
    if(!a)return;
    if(!ext||!["mid","midi","wav"].includes(ext)||b&&!(midi?/\.midi?$/i:/\.wav$/i).test(b.name)||
        !a.size||a.size>(midi?524288:33554432)||b&&(!b.size||b.size>(midi?524288:33554432))){
      say("Kiểm tra định dạng và dung lượng tệp.");return;
    }
    const ctl=new AbortController(); pending.current=ctl;wait(true);say("Đang đo…");
    const q=new URLSearchParams({ext,size:String(a.size),style,goal,role});
    mapping.current?.querySelectorAll("input").forEach(i=>{if(i.value)q.set(i.name,i.value)});
    if(b){q.set("expected",result?.source??"");q.set("aligned",String(aligned))}
    try{
      const response=await fetch("/api/v1/inspect14?"+q,{method:"POST",headers:{"x-classroom":"1",...(teacher?studyHeader("inspect"):{})},
        body:b?new Blob([a,b]):a,signal:ctl.signal});
      const value=await response.json();
      if(ctl.signal.aborted)return;
      if(!response.ok){say(value.detail||"Kiểm tra tệp, kênh và ô nhịp.");return}
      if(round&&previous.includes(value.source)){say("Đoạn này trùng A hoặc B. Hãy tự làm trên đoạn khác.");return}
      if(round&&value.clips)value.clips[0].name="C · Gốc";
      set(value);say("Đã đo trên máy.");
    }catch{if(!ctl.signal.aborted)say("Chưa kết nối được. Giữ tệp và thử lại.")}
    finally{if(pending.current===ctl)wait(false)}
  }
  return <section>
    <p>{round?"C · Tự làm trên đoạn mới, không xem mẫu.":"Dự đoán điểm cần sửa rồi xuất cùng đoạn từ FL Studio."} WAV 0,5–30 s, tối đa 32 MiB hoặc MIDI 512 KiB. Đóng bảng để bỏ dữ liệu tạm.</p>
    {!round&&<label>Dự đoán trước khi nghe · tùy chọn
      <input value={prediction} maxLength={180} placeholder="Mình sẽ nghe rõ điểm nhấn nào?" onChange={e=>predict(e.target.value)}/>
    </label>}
    <div className="inspectInputs">
      <label>{round?"Đoạn C":"Nguồn A"}<input key={round} type="file" accept=".wav,.mid,.midi" onChange={e=>{clear();setA(e.target.files?.[0])}}/></label>
      <label>Phong cách thử<select value={style} onChange={e=>{clear();choose(e.target.value)}}><option value="">Tự chọn</option>{styles.map(k=><option key={k}>{k}</option>)}</select></label>
    </div>
    <div className="inspectInputs">
      <label>Vai trò<select value={role} onChange={e=>{clear();assign(e.target.value)}}>
        <option value="unknown">Chưa biết</option><option value="mix">Bản phối</option><option value="stem">Stem riêng</option>
      </select></label>
      <label>Mục tiêu nghe<select value={goal} onChange={e=>{clear();aim(e.target.value)}}>
        <option value="auto">Theo đoạn đã chọn</option><option value="timing">Vị trí đầu nốt</option>
        <option value="space">Khoảng thở giọng hát</option><option value="groove">Độ nhún</option>
        <option value="mono">Độ rõ khi gộp mono</option><option value="hook">Tương phản trước hook</option>
      </select></label>
    </div>
    {midi&&<div ref={mapping} className="inspectInputs" onChange={clear}>
      {["Kênh kick","Nốt kick","Kênh bass","Ô vào hook"].map((label,i)=><label key={i}>{label}<input type="number" name={["channel","pitch","bass","hook"][i]} min={i===1?0:1} max={[16,127,16,65536][i]}/></label>)}
    </div>}
    {result?.card&&<div className="tutor15">
      <strong>Đo được · {result.card.method}</strong>
      <p>{result.card.measured}</p><small>{result.card.limit}</small>
      <p>{result.card.hypothesis}</p><b>Thử nghe</b><p>{result.card.action}</p>
      <small>{result.card.check}</small>
    </div>}
    {result&&(result.midi?<Notes m={result.midi} note={result.card?.note}/>:<Signals r={result} stop={stop} say={say}/>)}
    {teacher&&result&&<Tutor key={result.teacher15?.id??"none"} ticket={result.teacher15}/>}

    {result&&!round&&<>
      <label>Bản sửa B<input type="file" accept={midi?".mid,.midi":".wav"} onChange={e=>{
        pending.current?.abort();wait(false);say("");explain("");confirm(false);setB(e.target.files?.[0]);
        set({...result,card:undefined,midi_b:undefined,revision_b:undefined,teacher15:undefined,pair:undefined,rows:result.rows?.slice(0,1),clips:result.clips?.slice(0,1)});
      }}/></label>
      {b&&<label><input type="checkbox" checked={aligned} disabled={busy||!!result.pair||!!result.midi_b} onChange={e=>confirm(e.target.checked)}/> Cùng dự án, cùng đoạn và mốc xuất</label>}
    </>}
    {busy?<button onClick={()=>{pending.current?.abort();wait(false);say("Đã hủy.")}}>Hủy đo</button>:
      (!result||b&&!result.pair&&!result.midi_b)&&<button disabled={!a||!!b&&!aligned} onClick={()=>void run()}>{b?"So A với B":round?"Đo C":"Đo A"}</button>}
    <div role="status">{status}</div>
    {(result?.pair||result?.midi)&&!round&&<>
      {prediction&&<p>Dự đoán ban đầu · {prediction}</p>}
      <label>Bạn đổi gì, nghe thấy gì và khi nào sẽ hoàn tác?<textarea value={why} onChange={e=>explain(e.target.value)}/></label>
      <button disabled={!why.trim()} onClick={()=>{remember([result.source,result.pair?.revision??result.revision_b??""]);clear();predict("");setA(undefined);next(1)}}>Tự thử đoạn C</button>
    </>}
  </section>;
}
