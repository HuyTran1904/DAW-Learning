import {useEffect,useRef,useState} from "react";
import {Link,useBlocker} from "react-router-dom";
import {request} from "./http";
import type {Song, SongRevision, SongWrite, Workshop, Milestone, ReviewMetric} from "./models";
import {Audition} from "./Workshops";
import {StudioReview} from "./StudioReview";
import {compareMetric, displayValue, measures} from "./submissionMetrics";
import {adjust, goal, initialSong, marks, markStep, paths, stages, starting} from "./songCourse";
import {Studies} from "./Studies";
import {ClapLab} from "./ClapLab";
import "./song.css";

const kinds:ReviewMetric["kind"][]=["groove","voicing","groove","lowend","melody","arrangement","vocal","arrangement","arrangement","reference"];

export function FirstSong(){
  const suggestion=new URLSearchParams(location.search).get("style");
  const recommended=Object.keys(paths).find(k=>k===suggestion) as Song["style"]|undefined;
  const [apply,confirmStyle]=useState(false);
  const [profile,name]=useState("");
  const [project,title]=useState("");
  const [song,set]=useState<Song>();
  const [rev,version]=useState(0);
  const [older,select]=useState(1);
  const [pending,retry]=useState<SongWrite>();
  const [busy,wait]=useState(false);
  const [dirty,changed]=useState(false);
  const [switching,switchSong]=useState(false);
  const blocker=useBlocker(dirty||busy&&!!song);
  const prompt=useRef<HTMLDialogElement>(null);
  const blocked=switching||blocker.state==="blocked";
  const saving=useRef(false);
  useEffect(()=>{
    const node=prompt.current;
    if(blocked&&node&&!node.open)node.showModal();
    else if(!blocked)node?.close();
  },[blocked]);
  const [status,say]=useState("");
  const [epoch,reset]=useState(0);
  const [items,load]=useState<Workshop[]>([]);
  const [refresh,reload]=useState(0);
  const top=useRef<HTMLHeadingElement>(null);
  useEffect(()=>{
    let live=true;
    request<Workshop[]>("workshops").then(rows=>{if(live)load(rows)}).catch(()=>{if(live)load([])});
    return ()=>{live=false};
  },[refresh]);
  useEffect(()=>{
    if(!dirty&&!busy)return;
    const block=(event:BeforeUnloadEvent)=>event.preventDefault();
    window.addEventListener("beforeunload",block);
    return ()=>window.removeEventListener("beforeunload",block);
  },[dirty,busy]);
  function update(next:Song){
    retry(undefined);set(next);changed(true);say("");
  }
  function move(){
    window.dispatchEvent(new Event("stopcoach"));
    reset(n=>n+1);
    top.current?.scrollIntoView({block:"start"});
    top.current?.focus({preventScroll:true});
  }
  async function open(revision=0){
    wait(true);
    try{
      const row=await request<SongRevision|null>("songs/read","POST",{profile,project,revision});
      if(revision && row){
        update(row.song);
        say("Đang xem bản "+revision+". Lưu để khôi phục thành bản mới.");
      }else{
        set(row?.song??(recommended&&apply?{...initialSong(),style:recommended}:initialSong()));version(row?.revision??0);
        changed(false);retry(undefined);
        say(row?"Đã mở bản "+row.revision:"Dự án mới · Chưa lưu");
      }
      move();
    }catch{say("Không mở được sổ. Kiểm tra kết nối và tên hồ sơ.")}
    finally{wait(false)}
  }
  async function save(next:Song){
    if(!next.key.trim()||!next.section.trim()||!next.mood.trim()||!Number.isInteger(next.bpm)||next.bpm<30||next.bpm>300){
      say("Điền giọng, cảm xúc, đoạn và tempo nguyên từ 30 đến 300 BPM.");return;
    }
    if(song && next.cursor!==song.cursor && song.steps[song.cursor].mark==="new"){say("Chọn trạng thái hoặc bỏ qua có lý do trước khi tiếp tục.");return;}
    if(next.steps.some(s=>s.mark==="skipped"&&!s.note.trim())){
      say("Cần ghi lý do bỏ qua.");return;
    }
    if(saving.current)return;
    saving.current=true;
    const payload=pending??{profile,project,revision:rev,song:next,operation:crypto.randomUUID()};
    wait(true);
    try{
      const row=await request<SongRevision>("songs","PUT",payload);
      set(row.song);version(row.revision);changed(false);retry(undefined);
      say("Đã lưu bản "+row.revision);
      if(row.song.cursor!==song?.cursor)move();
      return true;
    }catch(e){
      if(e instanceof Error && e.message==="conflict"){
        retry(undefined);say("Tab khác đã lưu. Sao chép ghi chú rồi mở lại bản mới nhất.");
      }else{
        retry(payload);changed(true);say("Chưa xác nhận lưu. Thử gửi lại cùng lượt.");
      }
    }finally{saving.current=false;wait(false)}
  }
  function stay(){
    switchSong(false);
    blocker.reset?.();
  }
  function proceed(){
    if(blocker.state==="blocked"){blocker.proceed();return;}
    switchSong(false);
    set(undefined);title("");changed(false);retry(undefined);say("");select(1);move();
  }
  function leave(){
    if(dirty)switchSong(true);
    else proceed();
  }
  const heading=<h1 tabIndex={-1} ref={top}>Làm bài nhạc đầu tiên</h1>;
  if(!song)return <div className="mixCoach songDesk">
    {heading}
    <Link to="/learn/self">Tự làm nhạc · học theo đề</Link>
    <p>Từ một câu nhạc đến bản xuất đầu tiên trong FL Studio. Bắt đầu với Pop R&B hoặc chọn dòng nhạc khác ở chặng đầu.</p>
    <form onSubmit={e=>{e.preventDefault();void open()}}>
      <fieldset disabled={busy} className="tools">
        <label>Hồ sơ làm nhạc<input value={profile} maxLength={48} onChange={e=>name(e.target.value)}/></label>
        <button type="button" disabled={!profile.trim()||profile.length>35}
            onClick={()=>name(profile.trim()+" #"+crypto.randomUUID().slice(0,10))}>Tạo mã riêng nếu trùng tên</button>
          <small>Giữ tên kèm mã cho lần sau. Mã mới mở hồ sơ trống, không ghép sổ cũ.</small>
          <label>Tên bài<input value={project} maxLength={60} onChange={e=>title(e.target.value)}/></label>
        {recommended&&<label><input type="checkbox" checked={apply} onChange={e=>confirmStyle(e.target.checked)}/>Dùng {paths[recommended][0]} cho bài mới</label>}
        <button className="cta" disabled={!profile.trim()||!project.trim()}>Tạo hoặc mở bài</button>
      </fieldset>
    </form>
    <small>Dùng lại đúng hai tên để tiếp tục. Lưu riêng trên máy, người dùng chung máy có thể mở. Sổ không lưu âm thanh hoặc khôi phục FLP.</small>
    <p role="status">{status}</p>
  </div>;
  const i=song.cursor;
  const step=song.steps[i];
  const [style,tip,keys]=paths[song.style];
  const sample=items.find(l=>l.id===song.style+"-"+keys.split(" ")[i]);
  const history=song.readings.filter(r=>r.algorithm==="studio-1"&&r.goal===goal(song)&&r.stage===i).map(r=>({...r.metric,note:"",date:r.date}));
  const comparable=history.length>=2 && compareMetric(history[0],history[1])!==undefined;
  const done=song.steps.every(s=>!s.stale&&["checked","skipped"].includes(s.mark));
  const change=(patch:Partial<Song>)=>update(adjust(song,patch));
  const mark=(patch:Partial<Milestone>)=>update(markStep(song,patch));
  const jump=(cursor:number)=>{update({...song,cursor});move()};
  return <div className="mixCoach songDesk">
    {heading}
    <dialog ref={prompt} className="songPrompt" aria-label="Thay đổi chưa lưu"
      onCancel={e=>{e.preventDefault();if(!busy)stay()}}>
      <h2>Thay đổi chưa lưu</h2>
      <p>Giữ thay đổi của “{project}” trước khi rời bài?</p>
      {blocked&&<p role="status">{busy?"Đang xử lý…":status}</p>}
      <div className="tools">
        <button autoFocus disabled={busy} onClick={stay}>Ở lại</button>
        <button disabled={busy} onClick={proceed}>Bỏ thay đổi</button>
        <button className="cta" disabled={busy} onClick={async()=>{if(await save(song))proceed()}}>Lưu rồi đi</button>
      </div>
    </dialog>
    <div className="tools"><b>{profile} / {project}</b><span>{style} · {song.key} · {song.bpm} BPM · {song.section}</span>
      <button disabled={busy} onClick={leave}>Đổi bài</button>
      <button disabled={busy||!!pending} onClick={()=>save(song)}>Lưu dở</button>
      {rev>0&&<button disabled={busy} onClick={()=>{if(!dirty||window.confirm("Bỏ thay đổi và mở lại?"))void open()}}>Mở lại bản mới nhất</button>}
    </div>
    <div role="status">{status}{dirty?" · Chưa lưu":""}</div>
    {pending&&<button disabled={busy} onClick={()=>save(pending.song)}>Gửi lại cùng lượt</button>}
    <Studies key={JSON.stringify(['study',profile,project,song.style])} profile={profile} project={project} style={song.style}/>
    <ClapLab key={JSON.stringify([profile,project,song.style])} profile={profile} project={project} style={song.style}/>
    <div className="songTimelineRibbon" aria-hidden="true">
      <div className="songRibbonMeta">
        <span>TIẾN TRÌNH SẢN XUẤT 10 CHẶNG</span>
        <span>
          {song.steps.filter((s) => !s.stale && ["checked", "submitted", "skipped"].includes(s.mark)).length}/10 hoàn tất · Bản {rev}
        </span>
      </div>
      <div className="songRibbonTrack">
        {stages.map(([label], idx) => {
          const st = song.steps[idx];
          const stateClass =
            idx === i
              ? " current"
              : st.stale
                ? " stale"
                : st.mark === "checked" || st.mark === "submitted"
                  ? " done"
                  : st.mark === "tried" || st.mark === "read"
                    ? " active"
                    : "";
          return (
            <div key={label} className={"songRibbonNode" + stateClass}>
              <b>{String(idx + 1).padStart(2, "0")}</b>
              <small>{idx === 6 && song.vocal ? "Vocal" : label}</small>
            </div>
          );
        })}
      </div>
    </div>
    <fieldset disabled={busy||!!pending} className="songGrid">
      <div className="labSteps">{stages.map(([label],j)=>
        <button key={label} data-mark={song.steps[j].stale ? "stale" : song.steps[j].mark} aria-current={j===i?"step":undefined} onClick={()=>jump(j)}>
          {j+1}. {j===6&&song.vocal?"Vocal":label}<small>{song.steps[j].stale?"Kiểm lại":marks[song.steps[j].mark]}</small>
        </button>)}</div>
      <div className="labBody" key={epoch}>
        <small>Chặng {i+1}/10 · {song.vocal?"Có lời":"Instrumental"} · Chưa có người duyệt</small>
        <h2>{i===6&&song.vocal?"Vocal":stages[i][0]}</h2>
        {i===0&&<div className="songOptions">
          <label>Dòng nhạc<select value={song.style} onChange={e=>change({style:e.target.value as Song["style"]})}>
            {Object.entries(paths).map(([k,[label]])=><option value={k} key={k}>{label}</option>)}</select></label>
          <label>Điểm bắt đầu<select value={song.seed} onChange={e=>change({seed:e.target.value as Song["seed"]})}>
            {Object.entries(starting).map(([k,label])=><option value={k} key={k}>{label}</option>)}</select></label>
          <label>Cảm xúc<input maxLength={60} value={song.mood} onChange={e=>change({mood:e.target.value})}/></label>
          <label>Giọng thử<input maxLength={24} value={song.key} onChange={e=>change({key:e.target.value})}/></label>
          <label>Tempo thử<input type="number" value={song.bpm||""} onChange={e=>change({bpm:Number(e.target.value)})}/></label>
          <label>Đoạn trên Playlist<input maxLength={48} value={song.section} onChange={e=>change({section:e.target.value})}/></label>
          <label><input type="checkbox" checked={song.vocal} onChange={e=>change({vocal:e.target.checked})}/> Có lời</label>
        </div>}
        <div className="labTry"><b>Trong FL Studio</b>
          <p>{i===6&&song.vocal?"Thu một câu giọng khô. Tắt bè đệm rồi bật lại ở cùng chữ. ":null}{stages[i][1]}</p>
          <small>Nghe kiểm tra</small><p>{stages[i][2]}</p>
        </div>
        <details><summary>Thử theo {style}</summary><p>{tip}</p>
          {sample&&<><p>{sample.action}</p><p>{sample.hint}</p><a href={sample.url} target="_blank" rel="noreferrer">{sample.reference}</a></>}
        </details>
        {sample && ![0,1,2,3,4,5].some(stage=>stage===i&&(
          stage===0 || [["nine","near"],["hat","push","roll"],["pocket","tail"],["hook","answer"],["lift"]][stage-1]?.includes(sample.pair)
        ))?<p>Tự thực hành A/B · Giữ bản đầu, thử trên bản sao rồi so cùng mốc.</p>:sample?<Audition key={sample.id} item={sample} unavailable={()=>load([])}/>:
          <button onClick={()=>reload(n=>n+1)}>Kiểm tra lại nguồn mẫu nghe</button>}
        <small>Giữ 48 lần đo mới nhất trong bản hiện tại. Mẫu của lộ trình có giọng và tốc độ riêng. Chọn lại MIDI hoặc WAV để đo, chỉ lưu chỉ số khi ghi vào nhật ký rồi lưu bài.</small>
        <StudioReview key={goal(song)} genre={style} initialKind={i===6&&!song.vocal?"melody":kinds[i]} history={history}
          add={row=>{const {date,kind,target,setup,value,used,total,extra}=row;
            const reading={date,metric:{kind,target,setup,value,used,total,extra},goal:goal(song),stage:i,algorithm:"studio-1" as const};
            update(markStep({...song,readings:[reading,...song.readings].slice(0,48)},{mark:"submitted",stale:false}));
          }}/>
        {i===8&&<Link to="/studio/analyze">Mở đo WAV sau khi lưu bài →</Link>}
        {step.stale&&<p role="alert">Mục tiêu đã đổi. Kiểm lại trước khi đánh dấu.</p>}
        {history.length>=2&&!comparable&&<p>Hai lần gần nhất khác thiết lập hoặc chưa đủ dữ liệu. Đo lại cùng mốc, mục tiêu và tham số trước khi so.</p>}
        {comparable&&<div className="tools">
          <span>So hai lần gần nhất · A trước, B sau</span>
          {["Giữ A","Giữ B","Chưa rõ"].map(choice=><button key={choice} onClick={()=>mark({
            note:[choice,step.note.replace(/^(Giữ A|Giữ B|Chưa rõ)( · |$)/,"").slice(0,300)].filter(Boolean).join(" · ")
          })}>{choice}</button>)}
        </div>}
        <label>Quyết định nghe hoặc lý do bỏ qua
          <input maxLength={320} value={step.note} onChange={e=>mark({note:e.target.value})}/></label>
        <div className="tools">
          <label>Trạng thái <select aria-label="Trạng thái" value={step.mark} onChange={e=>mark({mark:e.target.value as Milestone["mark"],stale:false})}>
            {Object.entries(marks).map(([k,label])=><option key={k} value={k} disabled={k==="submitted"&&!history.length}>{label}</option>)}
          </select></label>
          {step.stale&&<button onClick={()=>mark({mark:"checked",stale:false})}>Đã kiểm lại</button>}
          <button onClick={()=>mark({mark:"tried",stale:false})}>Luyện lại</button>
          <button className="cta" onClick={()=>save({...song,cursor:Math.min(9,i+1)})}>{i===9?"Lưu tổng kết":"Lưu và tiếp tục"}</button>
        </div>
        {i===9&&<p>{done?"Đã đi hết lộ trình.":"Còn chặng chưa tự kiểm hoặc cần xem lại."} Bỏ qua và tự kiểm không chứng minh thành thạo.
          {done&&!dirty&&<button onClick={leave}>Bắt đầu bài thứ hai</button>}</p>}
        <details><summary>Lịch sử · bản {rev} · {song.readings.length} lần đo</summary>
          {rev>1&&<div className="tools"><label>Bản cũ <input type="number" min={1} max={rev-1} value={older} onChange={e=>select(Number(e.target.value))}/></label>
          <button disabled={!Number.isInteger(older)||older<1||older>=rev||dirty} onClick={()=>open(older)}>Xem bản cũ</button></div>}
          {song.readings.map((r,j)=><p key={r.date+"-"+j}>{new Date(r.date).toLocaleString("vi-VN")} · {r.goal.split(" · ").map((value,i)=>{
            if(i===0)return paths[value as Song["style"]]?.[0]??value;
            if(i===1)return value==="vocal"?"Có lời":"Instrumental";
            if(i===2)return starting[value as Song["seed"]]?.split(" · ")[0]??value;
            return i===4?value+" BPM":value;
          }).join(" · ")} · {r.algorithm} · {measures[r.metric.kind].name} · {displayValue(r.metric)} · {r.metric.setup}</p>)}
        </details>
      </div>
    </fieldset>
  </div>
}
