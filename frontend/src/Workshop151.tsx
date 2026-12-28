import {useState} from "react";
import {CoachBook14,type Reflection} from "./PracticeMemory";

export type Lesson=Reflection["skill"];
export const studioLessons={
  voices:{
    label:"R&B · Chừa chỗ cho giọng",style:"R&B",goal:"space",
    predict:"Chọn một chữ ở cuối câu. Nếu tắt một bè đệm, phụ âm cuối sẽ rõ hơn hay câu sẽ trống?",
    hear:"Lặp hai ô trên Playlist. Ghi lại ô và chữ bạn muốn kiểm. Nghe giọng giữa cả bản phối.",
    edit:"Lưu bản sao. Tắt riêng một lớp đệm ở chữ đã chọn, giữ giọng và mức phát. Xuất B đúng hai ô.",
    check:"Đảo A/B ở cùng mức. Phụ âm rõ hơn hay câu mất độ đầy? Bản tổng không cho biết kênh nào che giọng.",
    retry:"Nghe riêng một chữ rồi mở lại cả câu. Nếu mất điểm tựa hòa âm, bật lại lớp đệm và thử rút ngắn một nốt.",
    transfer:"Chọn câu hát khác. Tự quyết định chừa khoảng ở đâu và nghe cả câu trước khi giữ thay đổi."
  },
  dynamics:{
    label:"Trap · Điểm nhấn kick và hi-hat",style:"Trap",goal:"groove",
    predict:"Nếu kick mạnh hơn và hi-hat nhẹ hơn mà vị trí không đổi, bạn sẽ gõ theo tiếng nào?",
    hear:"Mở Graph Editor → Velocity. Đối chiếu đầu nốt với click. Ghi lại độ nhún và lực snare.",
    edit:"Trên bản sao, đổi tương quan lực. Tăng kick và giảm hi-hat. Giữ snare, tempo, độ dài và mọi vị trí.",
    check:"So lực từng kênh rồi gõ theo cả nhịp. Lệch lưới có thể là chủ ý. MIDI chỉ cho thấy nốt và lực gửi đi.",
    retry:"Thử riêng một nhát rồi mở cả nhịp. Nếu lực đổi mà tiếng không đổi, kiểm phản ứng velocity của nhạc cụ.",
    transfer:"Chọn nhịp khác có độ nhún. Tự tạo tương phản lực rồi đối chiếu lại vị trí và snare."
  },
  hook:{
    label:"Pop hiện đại · So điệp khúc",style:"Pop",goal:"hook",
    predict:"Chọn đầu điệp khúc. Nếu chỉ đổi mức phát, bạn dự đoán điều gì sau cân mức?",
    hear:"Lặp đoạn chuyển vào điệp khúc. Gõ tay ở chữ đầu tiên và đánh dấu cùng mốc xuất.",
    edit:"Trên bản sao, chỉ hạ mức đầu ra. Xuất B từ đúng mốc A, giữ nguyên hiệu ứng và dàn nhạc.",
    check:"Bật cân RMS, nghe A rồi B tại cùng mốc, sau đó đảo lại. Khác mức có còn làm bạn chọn cùng bản?",
    retry:"Nếu vẫn khác, kiểm lại mốc xuất, xử lý đầu ra và tự động hóa. Khi chưa rõ lý do, giữ cả hai bản.",
    transfer:"Chọn điệp khúc khác, che tên và nghe sau cân mức. Khi nào bạn cần thêm dữ liệu trước khi chọn?"
  }
} as const;

export function Reflection151({lesson,method}:{lesson:Lesson;method:Reflection["practice"]}){
  const [note,write]=useState("");
  const [nonce]=useState(()=>crypto.randomUUID().replaceAll("-",""));
  return <>
    <label>Đoạn C khác gì và bạn tự quyết định thế nào?
      <textarea maxLength={600} value={note} onChange={e=>write(e.target.value)}/>
    </label>
    {note.trim()&&<>
      <p>Ôn sau 48 giờ và 7 ngày trên một đoạn khác. Sổ chỉ ghi bài, cách thực hành và thời điểm. Lời viết ở đây sẽ mất khi đóng bảng.</p>
      <CoachBook14 reflection={{skill:lesson,practice:method,nonce}}/>
    </>}
  </>;
}

export function Manual151({lesson}:{lesson:Lesson}){
  const [step,next]=useState(0),[text,write]=useState(""),[help,toggle]=useState(false);
  const course=studioLessons[lesson];
  const [notes,record]=useState<string[]>([]);
  const steps=[
    ["Dự đoán",course.predict],["A · Nghe bản gốc",course.hear],
    ["B · Sửa trên bản sao",course.edit.replace("Xuất B đúng hai ô.","Phát lại đúng hai ô.").replace("Xuất B","Phát B")],
    ["Tự giải thích",course.check.replace("Bật cân RMS","Cân mức nghe gần bằng nhau")],["Tự thử C",course.transfer]
  ];
  return <div className="study151">
    <small>Tự thực hành trong FL Studio. Chưa có tệp để kiểm số đo, mức nghe hoặc nhạc cụ.</small>
    {notes.length>0&&<details><summary>Xem ghi chú vừa thử</summary>
      {notes.map((note,index)=><p key={index}>{steps[index][0]} · {note}</p>)}
    </details>}
    <strong>{steps[step][0]}</strong><p>{steps[step][1]}</p>
    {step===4?<Reflection151 method="manual" lesson={lesson}/>:<>
      <label>Ghi điều sẽ thử hoặc điều vừa nhận thấy
        <textarea value={text} onChange={e=>write(e.target.value)} maxLength={600}/>
      </label>
      <div className="tools">
        <button type="button" disabled={!text.trim()} onClick={()=>{record([...notes,text]);next(step+1);write("");toggle(false)}}>{steps[step+1][0]}</button>
        <button type="button" onClick={()=>toggle(true)}>Chưa nghe ra</button>
      </div>
      {help&&<p>{course.retry}</p>}
    </>}
  </div>;
}
