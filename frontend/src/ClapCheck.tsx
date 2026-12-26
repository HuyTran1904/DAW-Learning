import {useEffect,useState} from "react";
import {Link} from "react-router-dom";
import {usePlayer} from "./audio";
import type {Score} from "./models";

const flag="clap.check.11";
export function inCheck(){
  try{return sessionStorage.getItem(flag)==="listen"}catch{return false}
}
function mark(active:boolean){
  try{if(active)sessionStorage.setItem(flag,"listen");else sessionStorage.removeItem(flag)}catch{/* current page still works */}
}

export function ClapCheck({score,finish}:{score:Score;finish:()=>void}){
  const {play,stop,playing,position,deviceError}=usePlayer();
  const [heard,unlock]=useState(false);
  const [hint,assist]=useState(false);
  const [message,say]=useState("");
  const [saved,stored]=useState(true);
  const cell=score.notes.filter(n=>n.track==="Clap").at(-1)!.tick/(score.ppq/4);
  const offset=cell-12;
  const labels=["Sớm","Đúng","Trễ"];
  const answer=Math.sign(offset)+1;
  useEffect(()=>{mark(true)},[]);
  useEffect(()=>{
    if(playing&&position>.96)unlock(true);
  },[playing,position]);
  function choose(i:number){
    stop();
    const result=i===answer;
    say((result?"Đúng rồi. ":"Thử đếm lại cùng tiếng click. ")+
      (offset?"Tiếng thứ hai vào "+labels[answer].toLowerCase()+" "+Math.abs(offset*150)+" ms. ":"Tiếng thứ hai khớp phách. ")+
      "Phách bốn nằm ở ô 13. "+(offset?"Đưa nốt về đó rồi so lại ở cùng tốc độ.":"Giữ vị trí rồi nghe lại."));
    mark(false);
    try{
      const key="clap.11."+(hint?"assisted":"independent");
      const rows=JSON.parse(localStorage.getItem(key)??"[]");
      localStorage.setItem(key,JSON.stringify([{at:Date.now(),choice:i,result,offset},...rows.slice(0,49)]));
    }catch{stored(false)}
  }
  return <section className="blindClap11">
    <Link to="/today">← Hôm nay</Link>
    <h1>Tự kiểm · Nghe tiếng vỗ tay</h1>
    <p>Đếm đều theo tiếng click. Tiếng vỗ tay thứ hai rơi vào đâu so với phách thứ tư?</p>
    <div className="tools">
      <button className="cta" onClick={()=>play(score,"clap",false,undefined,true)}>{playing?"Dừng nghe":"Nghe một vòng"}</button>
      {heard&&!message&&<button onClick={()=>assist(true)}>Xin gợi ý</button>}
    </div>
    {hint&&<p>Nghe khoảng cách từ click cuối đến tiếng vỗ tay. Nếu tiếng vỗ tay đến sau, hãy chọn Trễ.</p>}
    <div className="tools">{labels.map((label,i)=>
      <button key={label} disabled={!heard||!!message} onClick={()=>choose(i)}>{label}</button>)}</div>
    <p role="status">{deviceError||message||(heard?"Chọn theo điều bạn nghe.":"Nghe hết vòng trước khi chọn.")}</p>
    {!saved&&<p role="alert">Trình duyệt chưa lưu được lượt tự kiểm.</p>}
    {message?<button className="cta" onClick={finish}>Mở lưới để sửa và nghe lại</button>:
      <button onClick={()=>{mark(false);finish()}}>Chuyển sang hướng dẫn</button>}
  </section>
}
