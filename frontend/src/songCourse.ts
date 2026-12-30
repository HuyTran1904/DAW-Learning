import type { Milestone, Song } from "./models";

export const paths = {
  rnb: ["Pop R&B", "Thử Dm7 – B♭maj7 – F – C. Chừa nửa phách cho câu đáp.", "nine nine groove pocket response space double double final final"],
  neo: ["Neo-Soul", "Giữ C E G khi đổi Cmaj7 sang Am7. Đổi lực chạm thay vì thêm lớp.", "common common offset common touch attack colour colour final final"],
  pop: ["Modern Pop", "Lặp một motif hai ô. Bỏ một lớp ở verse để hook dễ nhận ra.", "hook layer variation verse hook break take layer final final"],
  trap: ["Trap", "Chỉnh cao độ 808 rồi cắt đuôi trước kick. So snare phách ba với nhịp đôi.", "roll tune roll tail space half space gain gain final"],
  ballad: ["Pop Ballad", "Bắt đầu piano thưa. Chỉ thêm bass ở nửa sau để nâng câu.", "breath left dynamic left answer build breath dynamic master final"],
};
export const starting = {
  blank:"Dự án trống · thêm FL Keys, thử ba nốt",
  loop:"Loop · đặt trên Playlist, kiểm hai đầu",
  midi:"MIDI · nhập vào Piano roll, chọn tiếng",
  voice:"Vocal · đặt câu thu trên Playlist, gõ theo",
};
export const marks = {new:"Chưa làm",read:"Đã đọc",tried:"Đã thử",submitted:"Đã nộp · Chờ tự kiểm",checked:"Đã tự kiểm",skipped:"Bỏ qua"};
export function stageStatus(step:Milestone){
  if(step.mark==="skipped"&&!step.note.trim())return "missing";
  if(step.stale)return "stale";
  return step.mark;
}
export function songProgress(song:Song){
  const states=song.steps.map(stageStatus);
  const count=(key:ReturnType<typeof stageStatus>)=>states.filter(s=>s===key).length;
  const checked=count("checked"), skipped=count("skipped");
  return {checked,skipped,stale:count("stale"),submitted:count("submitted"),done:checked+skipped===stages.length};
}
export const stages = [
  ["Ý tưởng","Chọn một cảm xúc. Gõ theo click ở tempo thử, sau đó giảm 5 BPM.","Chọn tốc độ cho phép ngân hết câu. Nếu bí, thử 80 và 95 BPM rồi ghi cảm giác."],
  ["Vòng hợp âm","Trong Piano roll vẽ mỗi hợp âm một ô, lặp đủ 4–8 ô. So thế gốc với bè gần nhất.","Giữ một nốt chung để bớt nhảy. Thử D F A → B♭ D F rồi đưa B♭ xuống dưới, giữ D F ở cùng cao độ. Nghe riêng bè trên."],
  ["Groove","Trong Channel rack đặt kick ở phách 1, clap ở 2 và 4, thêm hat xen kẽ. Nhân bản Pattern, lùi riêng hat nhẹ.","Để kick giữ mốc. So bản thẳng và bản nhấn lệch với metronome. Bí thì bỏ bớt hat, kiểm lại swing và phách đầu."],
  ["Bass","Ở kênh bass vẽ nốt gốc theo kick, thử cao hơn một quãng tám. Rút ngắn đuôi trên bản sao.","Nghe kick riêng rồi ghép. Nếu đầu kick dễ nhận hơn, thử giữ khoảng hở. Nốt ngân chồng có thể là chủ ý."],
  ["Hook","Vẽ ba nốt, nghỉ một phách, lặp lại và đổi riêng nốt cuối.","Tắt phần đệm, hát lại sau mười giây. Nếu khó nhớ, thử bớt một nốt thay vì tăng âm lượng."],
  ["Bố cục","Đặt marker trên Playlist cho mở đầu, verse, hook và kết. Nhân loop rồi rút một lớp trước hook.","Phát từ hai ô trước đến hai ô sau mỗi mốc. Tắt màn hình, bạn có nhận ra chỗ đổi đoạn? Nếu chưa, thử một nhịp nghỉ."],
  ["Lead","Đặt câu dẫn ở khoảng trống của phần đệm. So riêng và ghép trên Mixer.","Ngân theo câu chính. Nếu khó nghe, thử tắt một lớp cùng âm vực. Chưa có stem riêng thì chưa biết lớp nào che câu."],
  ["Mix","Cân fader trên Mixer trước. Trên bản sao thử một thay đổi EQ nhỏ, giữ nguyên nén, panorama và reverb.","Bật tắt hiệu ứng cùng mốc và cùng độ lớn cảm nhận. So mono rồi stereo, chú ý đuôi vang. Nếu không nghe lợi ích, giữ bản đầu."],
  ["Bản xuất","File → Export → WAV, chọn Full song. Nhập lại tệp vào Playlist trống, không qua chuỗi master cũ.","Nghe đầu và đuôi, kiểm đỉnh, độ lớn và mono. Nếu mất đuôi, kiểm vùng xuất và tail. Không có mức LUFS bắt buộc."],
  ["Tổng kết","Đặt bản đầu và cuối cùng mốc, cân mức rồi solo luân phiên. Ghi mốc nghe, lý do giữ A hoặc B và điều chưa chắc.","Thử quyết định đó với một vòng khác. Chỉ so số đo cùng điều kiện, chưa thể suy ra thành thạo."],
];
export const initialSong=():Song=>({
  version:1,style:"rnb",seed:"blank",vocal:true,key:"Rê thứ",section:"Ô 1–8",bpm:88,mood:"Êm dịu",
  cursor:0,steps:stages.map(()=>({mark:"new",note:"",stale:false})),readings:[],
});
export function goal(song:Song){
  return [song.style,song.vocal?"vocal":"lead",song.seed,song.key,song.bpm,song.mood,song.section].join(" · ");
}
export function markStep(song:Song,patch:Partial<Milestone>):Song{
  return {...song,steps:song.steps.map((s,i)=>i===song.cursor?{...s,...patch}:s)};
}
export function adjust(song:Song,patch:Partial<Song>):Song{
  const next={...song,...patch};
  if(goal(song)===goal(next))return next;
  return {...next,steps:song.steps.map(s=>s.mark==="new"?s:{...s,stale:true})};
}
