import { useEffect, useState } from "react";
import { request } from "./http";
import { CoachPlayer } from "./CoachPlayer";
import { paths } from "./songCourse";
import type { Book, ClapReply, Take } from "./models";

type Identity = Pick<Book,"profile"|"project"|"style">;
export function ClapLab(props:Identity) {
  const [late,delay]=useState(false);
  const [show,toggle]=useState(false);
  return <details className="clapLab" open={show} onToggle={e=>toggle(e.currentTarget.open)}>
    <summary>Làm đoạn {paths[props.style][0]} 8 ô · Mới bắt đầu</summary>
    {show && <>
      <p>Đếm 1 · 2 · 3 · 4 và giữ tiếng vỗ tay (clap) đều ở phách 2 và 4. Bài riêng ở 120 BPM, 4/4, từ giây 0 đến 16.</p>
      <label><input type="checkbox" checked={late} onChange={e=>delay(e.target.checked)}/> Chủ ý đặt clap sau phách 50 ms</label>
      <Lesson key={String(late)} {...props} target={late?50:0}/>
    </>}
  </details>;
}

function Lesson({profile,project,style,target}:Identity & {target:0|50}) {
  const [answer,set]=useState<ClapReply>();
  const [status,say]=useState("");
  const [position,seek]=useState(0);
  const region=answer?.regions?.[position];
  const [wave,report]=useState("");
  const [busy,wait]=useState(false);
  const state=answer?.state;
  const identity={profile,project,style,target};
  useEffect(()=>{
    let live=true;
    request<ClapReply>("clap/book","POST",{profile,project,style,target}).then(row=>{
      if(live){set(row);say(row.state.a?"Đã mở số đo đã lưu.":"")}
    }).catch(()=>{if(live)say("Không đọc được sổ. Đóng rồi mở lại bài tập.")});
    return ()=>{live=false};
  },[profile,project,style,target]);
  async function book(op:"save"|"forget"){
    wait(true);
    try{
      seek(0);
      set(await request<ClapReply>("clap/book","POST",{...identity,...state,op,consent:op==="save"}));
      say(op==="save"?"Đã lưu số đo trên máy.":"Đã xóa số đo của mục tiêu này.");
    }catch{say("Chưa ghi được. Kiểm tra kết nối hoặc mở lại để lấy bản mới nhất.")}
    finally{wait(false)}
  }
  async function send(file:File,slot:"a"|"b"|"wave"){
    wait(true);say("");
    try{
      const reply=await fetch("/api/v1/clap/"+(slot==="wave"?"wave":"take?target="+target),{
        method:"POST",headers:{"x-classroom":"1"},body:file,signal:AbortSignal.timeout(20000)});
      if(!reply.ok){
        const error=await reply.json();
        say(typeof error.detail==="string"?error.detail:"Kiểm tra định dạng và độ dài tệp. Số đo cũ vẫn được giữ.");
        return;
      }
      if(slot==="wave"){report(await reply.json());return}
      const take:Take=await reply.json();
      const updated=slot==="a"?{a:take,b:null}:{a:state?.a,b:take};
      seek(0);
      set(await request<ClapReply>("clap/compare","POST",{...identity,...updated,revision:state?.revision}));
      say("Bản xem thử · Lưu trước khi đóng hoặc đổi mục tiêu.");
    }catch{say("Chưa nhận được kết quả. Thử gửi lại tệp.")}
    finally{wait(false)}
  }
  function upload(slot:"a"|"b"|"wave",caption:string){
    return <label>{caption}<input type="file" accept={slot==="wave"?".wav":".mid,.midi"}
      onChange={e=>{const f=e.target.files?.[0]; e.target.value=""; if(f)void send(f,slot)}}/></label>;
  }
  return <>
    {answer && <fieldset disabled={busy}>
      <small>Clap v1 · {target?"+50 ms":"Đánh thẳng"} · Mốc theo MIDI, không đánh giá âm sắc hay độ trễ thiết bị.</small>
      <h3>{answer.feedback}</h3>
      <p>{answer.action}</p>
      {region && <><div className="tools">{answer.regions?.map((r,i)=>
        <button key={r.bar} type="button" aria-pressed={i===position} onClick={()=>seek(i)}>So A/B ô {r.bar}</button>)}</div>
        <p>{region.comparison}</p></>}
      <CoachPlayer key={JSON.stringify([state,position])} clips={region?.clips??answer.clips} range={[0,2]} say={say}/>
      <p><strong>Bài clap riêng · 120 BPM</strong> · Nghe lại một ô bằng âm tổng hợp. <a download="clap-120.mid" href={"data:audio/midi;base64,"+answer.exercise}>Tải mẫu MIDI 8 ô</a></p>
      <p>Giữ cùng bản phối, điểm đầu, 120 BPM và nhịp 4/4. Chỉ so 16 lần bấm nốt 39 kênh 10. Độ chính xác đến tick trong tệp, sai số khi nghe lại tối đa nửa tick ở PPQ 480.</p>
      <div className="tools">
        {upload("a","Nộp MIDI A")}
        {state?.a && upload("b","Nộp MIDI B")}
      </div>
      {state?.a && <div className="tools">
        <button onClick={()=>void book("save")}>Đồng ý lưu số đo clap trên máy</button>
        {state.revision && <button onClick={()=>void book("forget")}>Thu hồi và xóa số đo clap</button>}
        <small>Chỉ lưu độ lệch trong hồ sơ và bài này. Dùng chung máy có thể đọc được. Không cộng XP.</small>
      </div>}
      {state?.b && <p>Ôn buổi sau · {style==="trap"?"Thêm cụm hi-hat trước ô cuối":style==="pop"?"Đổi nhịp đệm ở hook":"Đổi xếp bè phía trên bass"}. Giữ clap, thử nộp lại trong một dự án mới.</p>}
      <details><summary>Kiểm tra WAV trước khi xuất</summary>
        {upload("wave","WAV tối đa 32 giây")}
        <p>{wave}</p>
      </details>
    </fieldset>}
    <p role="status">{busy?"Đang kiểm tra…":status}</p>
  </>;
}
