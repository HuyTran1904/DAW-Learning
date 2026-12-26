import { useEffect, useRef, useState } from "react";
import { ArrowRight, BookOpen, Headphones, X } from "lucide-react";
import { request } from "./http";
import { ListeningComparison } from "./ListeningComparison";
import type { Workshop, WorkshopAudio } from "./models";
import "./workshops.css";

const normalize=(value:string)=>value.toLowerCase().replaceAll("đ","d").normalize("NFD")
  .replace(/\p{M}/gu,"").replace(/[^a-z0-9]+/g," ").trim();

export function Audition({item,stop,unavailable}:{
  item:Workshop;stop?:()=>void;unavailable:()=>void;
}){
  const [pair,show]=useState<WorkshopAudio>();
  const [status,say]=useState("");
  const [loading,wait]=useState(false);
  const token=useRef(0);
  useEffect(()=>()=>{token.current++;},[]);
  async function listen(){
    const current=++token.current;
    wait(true);
    try{
      const data=await request<WorkshopAudio>("workshops/"+item.id+"/audio");
      if(current===token.current) show(data);
    }catch{
      if(current===token.current) unavailable();
    }finally{
      if(current===token.current) wait(false);
    }
  }
  if(item.pair==="self")return <p><b>Tự thực hành A/B</b> · {item.id==="rnb-double"?"Thu hai lượt hát độc lập. So giọng đơn với bản thêm lượt hát thứ hai, cân mức rồi nghe rõ từng chữ.":"Giữ bản gốc, thử trên bản sao rồi nghe lại cùng mốc."}</p>;
  return <div className="labAudio">
    {!pair ? <button type="button" disabled={loading} onClick={listen}>
      <Headphones size={16}/> {loading?"Đang tạo trên máy…":"Nghe A/B · "+item.study}
    </button> : <>
      <small>Minh họa tự soạn · {pair.bpm} BPM · 4/4 · {pair.seconds.toFixed(2)} giây · cân RMS</small>
      <ListeningComparison clips={pair.clips} range={[0,pair.seconds]} stop={stop} say={say} prompt={pair.prompt}/>
      <div className="tools">{["A","B"].map(v=>
        <a key={v} href={"/api/v1/workshops/"+item.id+"/"+v+".mid"} download>Tải MIDI {v}</a>)}
      <small>MIDI giữ nốt và nhịp. Âm sắc phụ thuộc nhạc cụ khi nhập.</small></div>
    </>}
    <span aria-live="polite">{status}</span>
  </div>;
}

export function Workshops({initial,close,rate,stop}:{
  initial:string; close:()=>void; rate:(lesson:Workshop,repeat:boolean)=>void; stop?:()=>void;
}){
  const dialog=useRef<HTMLDialogElement>(null);
  const heading=useRef<HTMLHeadingElement>(null);
  const [key,pick]=useState(initial);
  const [items,load]=useState<Workshop[]>([]);
  const [error,fail]=useState(false);
  const [attempt,retry]=useState(0);
  const [query,filter]=useState("");
  const [rated,mark]=useState(false);
  useEffect(()=>{
    const element=dialog.current!;
    element.showModal();
    window.dispatchEvent(new Event("stopcoach"));
    return ()=>{element.close();};
  },[]);
  useEffect(()=>{
    let live=true;
    request<Workshop[]>("workshops").then(data=>{
      if(!live)return;
      load(data);
      if(!key && data.length) pick(data[0].id);
      if(!data.length || key && !data.some(l=>l.id===key)) fail(true);
    }).catch(()=>{if(live)fail(true)});
    return ()=>{live=false};
  },[key,attempt]);
  useEffect(()=>{
    if(key && items.length){
      heading.current?.focus({preventScroll:true});
      dialog.current?.scrollTo(0,0);
    }
  },[key,items]);
  const current=items.find(l=>l.id===key);
  const styles=Array.from(new Set(items.map(l=>l.style)));
  const matches=items.filter(l=>query ? normalize(l.title+" "+l.style+" "+l.goal).includes(normalize(query)):l.style===current?.style);
  function choose(id:string){
    if(id===key)return;
    window.dispatchEvent(new Event("stopcoach"));
    filter("");mark(false);load([]);pick(id);
  }
  return <dialog className="genreLab" aria-label="Lộ trình theo dòng nhạc" ref={dialog}
    onCancel={e=>{e.preventDefault();close()}}>
    <div className="labHeading">
      <BookOpen size={18}/><strong>Lộ trình theo dòng nhạc</strong>
      <small>FL Studio · Bài thực hành thử nghiệm</small>
      <button aria-label="Đóng lộ trình" onClick={close}><X size={18}/></button>
    </div>
    {error ? <div role="alert">Không tải được bài hoặc nguồn đã gỡ.
      <button onClick={()=>{fail(false);load([]);pick("");retry(n=>n+1)}}>Nạp lại danh mục</button>
    </div>:!current?<p aria-live="polite">Đang kiểm tra nguồn…</p>:<>
      <div className="labStyles">{styles.map(style=><button key={style} aria-pressed={style===current.style}
        onClick={()=>choose(items.find(l=>l.style===style)!.id)}>{style.split(" · ")[0]}</button>)}</div>
      <div className="labColumns">
        <div>
          <input type="search" aria-label="Tìm bài theo dòng nhạc" placeholder="Tìm trong các lộ trình" value={query} onChange={e=>filter(e.target.value)}/>
          <div className="labSteps">{matches.map(l=><button key={l.id} aria-current={l.id===key?"step":undefined}
            onClick={()=>choose(l.id)}><small>{query?l.style.split(" · ")[0]+" · ":""}{l.position}</small>{l.title}</button>)}
            {!matches.length && <p>Thử tìm theo tên kỹ năng hoặc dòng nhạc.</p>}</div>
        </div>
        <section className="labBody" key={key}>
          <small>{current.style} · Bài {current.position}</small>
          <h2 ref={heading} tabIndex={-1}>{current.title}</h2>
          <p>{current.goal}</p>
          <small>Chuẩn bị · {current.prerequisite}</small>
          <div className="labTry"><strong>Thử trong FL Studio</strong><p>{current.action}</p>
            <strong>Nghe trong bài của bạn</strong><p>{current.listen}</p></div>
          <Audition item={current} stop={stop} unavailable={()=>fail(true)}/>
          <p><strong>Tự kiểm tra · </strong>{current.check}</p>
          <details><summary>Khi gặp khó và nguồn tham khảo</summary>
            <p>{current.hint}</p><p>Dễ nhầm · {current.pitfall}</p><p>Lựa chọn khác · {current.exception}</p>
            <a target="_blank" rel="noreferrer" href={current.url}>{current.reference} · {current.section} ↗</a>
            <p>Tham khảo cho kỹ thuật liên quan. Ví dụ và bài tập do ứng dụng biên soạn, chưa có chuyên gia duyệt.</p>
          </details>
          <div className="tools">
            {rated?<span role="status">Đã thêm vào lịch ôn. Lưu hồ sơ để giữ cho lần sau.</span>:
              [true,false].map(repeat=><button key={String(repeat)} onClick={()=>{rate(current,repeat);mark(true)}}>
                {repeat?"Cần tập lại":"Đã tự kiểm tra"}</button>)}
            {current.next_id?<button className="cta" onClick={()=>choose(current.next_id)}>Bài sau <ArrowRight size={16}/></button>:
              <button onClick={close}>Trở về Coach</button>}
          </div>
        </section>
      </div>
    </>}
  </dialog>
}

export function usePublishedLabs(enabled:boolean){
  const [active,show]=useState<string[]>([]);
  useEffect(()=>{
    if(!enabled)return;
    let token=0;
    function refresh(){
      const current=++token;
      request<Workshop[]>("workshops").then(data=>{
        if(current===token)show(data.map(l=>"ref-lab-"+l.id));
      }).catch(()=>{if(current===token)show([])});
    }
    refresh();
    window.addEventListener("focus",refresh);
    return ()=>{token++;window.removeEventListener("focus",refresh)};
  },[enabled]);
  return active;
}
