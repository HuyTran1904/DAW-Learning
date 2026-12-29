import { useEffect, useRef, useState } from "react";
import { CoachPlayer } from "./CoachPlayer";
import type { CoachClip } from "./models";
import {Tutor,studyHeader,type Ticket} from "./Teacher15";
import {studioLessons,Manual151,Reflection151,type Lesson} from "./Workshop151";
import "./inspection14.css";

type Reading={rate:number;channels:number;length:number;peak:number;at:number;rail:number;rms:number;
  mono:number;bands:Record<string,number|null>;hz:number;quiet:number;gaps:number[][];spread:number|null;halves:number[]};
type Note={bar:number;beat:number;tick:number;pitch:number;channel:number;offset:number;velocity:number;
  seconds:number;duration:number;ticks:number;sustain:number};
type Map14={ppq:number;notes:Note[];tempo:number[][];meter:number[][];voices:[number,number,number[]][];
  overlaps:number[];contacts:number[]|null;hook:Note|null};
type Result={positions?:{n:number;at:number;change:number;text:string}[];drums?:{ok:boolean;why:string;confirmed:boolean};teacher15?:Ticket;revision_b?:string;midi_b?:Map14;
  card?:{measured:string;action:string;limit:string;hypothesis:string;check:string;method:string;at:number;note?:number};source:string;midi?:Map14;rows:Reading[];clips:CoachClip[];
  pair?:{revision:string;delta:number;trim:number[];changes:number[];same_shape:boolean;uncertain?:boolean}};
const styles=["R&B","Pop R&B","Neo-Soul","Trap","Trap Soul","Pop","V-Pop","Ballad","Mix"];
const num=(v:number)=>v.toFixed(4);
function Notes({m,note,keep}:{m:Map14;note?:number;keep?:boolean}){
  const n=m.notes[note??0];
  return <>
    <strong>{m.notes.length} nốt · {m.ppq} tick mỗi nốt đen</strong>
    <p>Ô {n.bar}, phách {n.beat} ({num(n.seconds)} s) · nốt {n.pitch} cách lưới 1/16 {n.offset} tick.
      {keep?"Nghe với click. Giữ đầu nốt, chỉ so độ nhấn.":"Đây có phải độ nhún chủ ý? Solo cùng click, thử dịch riêng nốt này trên bản sao. Giữ bản gốc nếu mất nhịp nhún."}</p>
    {m.hook&&<p>Đầu nốt đầu tiên trong ô hook đã chọn · {num(m.hook.seconds)} s, phách {m.hook.beat}.</p>}
    {!keep&&<p>{m.contacts===null?"Kênh nào là kick và bass? Điền ánh xạ rồi đo lại.":"Kick vào lúc bass đang giữ phím tại tick "+(m.contacts.join(", ")||"—")+". Chưa tính đuôi âm."}</p>}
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
  const [lesson,select]=useState<Lesson|"">("");
  const [manual,mode]=useState(false);
  return <details className="inspection14" onToggle={e=>show(e.currentTarget.open)}>
    <summary>Đo trên máy · WAV A/B hoặc MIDI</summary>
    {open&&<>
      <div className="picker151">
        <label>Bài thực hành
          <select value={lesson} onChange={e=>{select(e.target.value as Lesson|"");mode(false)}}>
            <option value="">Tự đo WAV hoặc MIDI</option>
            {Object.entries(studioLessons).map(([id,c])=><option key={id} value={id}>{c.label}</option>)}
          </select>
        </label>
        {lesson&&<button type="button" onClick={()=>mode(!manual)}>{manual?"Quay về đo tệp":"Chưa xuất được tệp · tập bằng tay"}</button>}
      </div>
      {manual&&lesson?<Manual151 key={lesson} lesson={lesson}/>:<Desk key={lesson} lesson={lesson} stop={stop} teacher={teacher}/>}
    </>}
  </details>;
}
function Desk({stop,teacher,lesson}:{stop?:()=>void;teacher?:boolean;lesson:Lesson|""}){
  const course=lesson?studioLessons[lesson]:undefined;
  const [draft,keep]=useState("");
  const [listened,heard]=useState(false);
  const [help,tip]=useState(false);
  const [prediction,predict]=useState("");
  const [previous,remember]=useState<string[]>([]);
  const [a,setA]=useState<File>(),[b,setB]=useState<File>(),[result,set]=useState<Result>();
  const [status,say]=useState(""),[busy,wait]=useState(false),[aligned,confirm]=useState(false);
  const [goal,aim]=useState<string>(course?.goal??"auto"),[role,assign]=useState(course?"mix":"unknown");
  const [style,choose]=useState<string>(course?.style??""),[why,explain]=useState(""),[round,next]=useState(0);
  const pending=useRef<AbortController|null>(null);
  const ext=a?.name.split(".").pop()?.toLowerCase(), midi=ext==="mid"||ext==="midi";
  const [mapped,confirmMap]=useState(false);
  const mapping=useRef<HTMLDivElement>(null);
  useEffect(()=>()=>pending.current?.abort(),[]);
  function clear(){
    heard(false);tip(false);pending.current?.abort(); wait(false);say("");set(undefined);setB(undefined);confirm(false);explain("");
  }
  async function run(){
    if(!a)return;
    if(course&&(!round&&!prediction.trim()||midi!==(lesson==="dynamics"))){
      say(!round&&!prediction.trim()?"Ghi dự đoán trước khi đo A.":lesson==="dynamics"?"Bài này dùng MIDI kênh 10.":"Bài này cần WAV. Bạn có thể chọn tập bằng tay.");return;
    }
    if(!ext||!["mid","midi","wav"].includes(ext)||b&&!(midi?/\.midi?$/i:/\.wav$/i).test(b.name)||
        !a.size||a.size>(midi?524288:33554432)||b&&(!b.size||b.size>(midi?524288:33554432))){
      say("Kiểm tra định dạng và dung lượng tệp.");return;
    }
    const ctl=new AbortController(); pending.current=ctl;wait(true);say("Đang đo…");
    const q=new URLSearchParams({ext,size:String(a.size),style,goal,role});
    if(lesson==="dynamics"&&!mapped){wait(false);say("Xác nhận ánh xạ kênh 10 trước, hoặc chọn tập bằng tay.");return}
    q.set("exercise",lesson==="dynamics"?"dynamics":"free");
    if(lesson==="dynamics")q.set("mapping","gm10");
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
  const compared=!!(result?.pair||result?.midi_b);
  const blocked=lesson==="dynamics"?!(result?.drums?.confirmed&&result.drums.ok):lesson==="hook"&&compared&&!result?.pair?.same_shape;
  return <section>
    {course&&<div className="study151" aria-live="polite">
      <strong>{round?"C · Tự vận dụng":compared?"So A/B và giải thích":result?"B · Một thay đổi":prediction.trim()?"A · Tìm mốc nghe":"Dự đoán trước khi thử"}</strong>
      <p>{round?course.transfer:compared?course.check:result?course.edit:prediction.trim()?course.hear:course.predict}</p>
      {lesson==="dynamics"&&<small>Quy ước bài MIDI · kênh 10, kick 36, hi-hat 42, snare 38. Dùng cách tập bằng tay nếu ánh xạ khác.</small>}
      {result?.drums&&result.card&&<>
        <strong>{result.card.measured}</strong>
        <p>{result.card.action}</p>
      </>}
      {lesson==="hook"&&blocked&&<p>Chưa xác nhận chỉ khác mức. Kiểm lại bản sao rồi chọn lại B.</p>}
      {lesson==="voices"&&result?.pair?.same_shape&&<p>Hai bản trùng sau cân mức trong sai số. Chưa xác nhận có lớp nào được tắt.</p>}
      {result&&<button type="button" onClick={()=>tip(true)}>Chưa nghe ra</button>}
      {help&&<p>{course.retry}</p>}
    </div>}
    {round===1&&draft&&<details><summary>Xem tự nhận xét A/B</summary><p>{draft}</p></details>}
    <p>{round?"C · Tự làm trên đoạn mới, không xem mẫu.":"Dự đoán điểm cần sửa rồi xuất cùng đoạn từ FL Studio."} WAV 0,5–30 s, tối đa 32 MiB hoặc MIDI 512 KiB. Đóng bảng để bỏ dữ liệu tạm.</p>
    {!round&&<label>Dự đoán trước khi nghe · {course?"ghi trước khi đo":"tùy chọn"}
      <input readOnly={!!course&&!!result} value={prediction} maxLength={180} placeholder="Mình sẽ nghe rõ điểm nhấn nào?" onChange={e=>predict(e.target.value)}/>
    </label>}
    <div className="inspectInputs">
      <label>{round?"Đoạn C":"Nguồn A"}<input key={round} type="file" accept=".wav,.mid,.midi" onChange={e=>{clear();confirmMap(false);setA(e.target.files?.[0])}}/></label>
      <label>Phong cách thử<select disabled={!!course} value={style} onChange={e=>{clear();choose(e.target.value)}}><option value="">Tự chọn</option>{styles.map(k=><option key={k}>{k}</option>)}</select></label>
    </div>
    <div className="inspectInputs">
      <label>Vai trò<select disabled={!!course} value={role} onChange={e=>{clear();assign(e.target.value)}}>
        <option value="unknown">Chưa biết</option><option value="mix">Bản phối</option><option value="stem">Stem riêng</option>
      </select></label>
      <label>Mục tiêu nghe<select disabled={!!course} value={goal} onChange={e=>{clear();aim(e.target.value)}}>
        <option value="auto">Theo đoạn đã chọn</option><option value="timing">Vị trí đầu nốt</option>
        <option value="space">Khoảng thở giọng hát</option><option value="groove">Độ nhún</option>
        <option value="mono">Độ rõ khi gộp mono</option><option value="hook">Tương phản trước hook</option>
      </select></label>
    </div>
    {lesson==="dynamics"&&midi&&<label><input type="checkbox" checked={mapped} onChange={e=>{clear();confirmMap(e.target.checked)}}/> Tôi xác nhận kênh 10 dùng kick 36, hi-hat 42 và snare 38 cho đoạn này</label>}
    {midi&&!course&&<div ref={mapping} className="inspectInputs" onChange={clear}>
      {["Kênh kick","Nốt kick","Kênh bass","Ô vào hook"].map((label,i)=><label key={i}>{label}<input type="number" name={["channel","pitch","bass","hook"][i]} min={i===1?0:1} max={[16,127,16,65536][i]}/></label>)}
    </div>}
    {result?.card&&<div className="tutor15">
      <strong>Đo được · {result.card.method}</strong>
      {!result.drums&&<p>{result.card.measured}</p>}<small>{result.card.limit}</small>
      {!result.drums&&result.midi_b&&!!result.positions?.length&&<details className="timing151">
        <summary>So từng đầu nốt đã đổi ({result.positions.length})</summary>
        <p>So B với A trong cùng ô. Nếu muốn bám lưới, xem bản nào gần vạch hơn.
          Nếu muốn giữ độ nhún, thử gõ theo từng bản khi tắt click.</p>
        <ol aria-label="Thay đổi vị trí theo ô nhịp">{result.positions.map(row=>
          <li key={row.n}>{row.text} · mốc A {num(row.at)} s
            <br/><strong>{row.change===0?"Hai bản cách lưới như nhau.":row.change<0
              ?"B bám lưới sát hơn A.":"A bám lưới sát hơn B."}</strong></li>)}</ol>
      </details>}
      {!course&&<><p>{result.card.hypothesis}</p><b>Thử nghe</b><p>{result.card.action}</p>
      <small>{result.card.check}</small></>}
      {lesson==="dynamics"&&<p>{result.card.hypothesis} {result.card.check}</p>}
      {course&&result.pair?.same_shape&&<p>{result.card.hypothesis}</p>}
    </div>}
    {result&&(result.midi?<Notes keep={!!course} m={result.midi} note={result.card?.note}/>:<Signals r={result} stop={stop} say={say}/>)}
    {teacher&&result&&<Tutor key={result.teacher15?.id??"none"} ticket={result.teacher15}/>}

    {result&&!round&&<>
      <label>Bản sửa B<input type="file" accept={midi?".mid,.midi":".wav"} onChange={e=>{
        pending.current?.abort();wait(false);say("");explain("");heard(false);tip(false);confirm(false);setB(e.target.files?.[0]);
        set({...result,positions:undefined,drums:undefined,card:undefined,midi_b:undefined,revision_b:undefined,teacher15:undefined,pair:undefined,rows:result.rows?.slice(0,1),clips:result.clips?.slice(0,1)});
      }}/></label>
      {b&&<label><input type="checkbox" checked={aligned} disabled={busy||!!result.pair||!!result.midi_b} onChange={e=>confirm(e.target.checked)}/> Cùng dự án, cùng đoạn và mốc xuất</label>}
    </>}
    {busy?<button onClick={()=>{pending.current?.abort();wait(false);say("Đã hủy.")}}>Hủy đo</button>:
      (!result||b&&!result.pair&&!result.midi_b)&&<button disabled={!a||!!b&&!aligned} onClick={()=>void run()}>{b?"So A với B":round?"Đo C":"Đo A"}</button>}
    <div role="status">{status}</div>
    {round===1&&result&&lesson&&<Reflection151 key={result.source} lesson={lesson} method={midi?"midi":"wav"}/>}
    {(course?compared:result?.pair||result?.midi)&&!round&&<>
      {course&&<label><input type="checkbox" checked={listened} onChange={e=>heard(e.target.checked)}/> Tôi đã so cùng mốc, kể cả khi chưa nghe ra</label>}
      {prediction&&<p>Dự đoán ban đầu · {prediction}</p>}
      <label>Bạn đổi gì, nghe thấy gì và khi nào sẽ hoàn tác?<textarea value={why} onChange={e=>explain(e.target.value)}/></label>
      <button disabled={!why.trim()||!!course&&(!listened||blocked)} onClick={()=>{if(course)keep(prediction+" · "+why);remember([result!.source,result!.pair?.revision??result!.revision_b??""]);clear();predict("");setA(undefined);next(1)}}>Tự thử đoạn C</button>
    </>}
  </section>;
}
