import { useEffect, useRef } from "react";
import { moved, transfer } from "./practice17";
import { BlindRound } from "./BlindRound";
import { EvidencePanel } from "./EvidencePanel";
import { useState } from "react";
import { Link } from "react-router-dom";
import { usePlayer } from "./audio";
import { answers, groove, idea, jobs, present, withFields, type Desk } from "./work16";
import { Fields, LessonLink, Steps, Waves, type FieldList } from "./WorkParts";

export function Beat({ desk }: { desk: Desk }) {
  const { data, change } = desk;
  const [muted,mute]=useState<string[]>([]);
  const [slow,slowDown]=useState(false);
  const [undo,remember]=useState<typeof data.pads>();
  function arrange(pads:typeof data.pads){
    const score=groove(pads);
    return {...score,bpm:slow?72:100,notes:score.notes.filter(n=>!muted.includes(n.track))};
  }
  const [blind, hide] = useState(false);
  const [heard, heardMask] = useState(0);
  const grid = useRef<HTMLDivElement>(null);
  const player = usePlayer((name, pos, peak) => {
    const cells = grid.current?.querySelectorAll<HTMLElement>("[data-on]");
    const cell = cells?.[Math.floor(pos * 16)];
    if (cell && cell.dataset.here !== "true") {
      cells?.forEach((c) => {
        c.dataset.here = String(c === cell);
      });
    }
    if (
      !document.hidden &&
      peak > 1e-5 &&
      pos >= 0.78 &&
      (name === "blind0" || name === "blind1")
    )
      heardMask((h) => h | (name === "blind0" ? 1 : 2));
  });
  useEffect(() => {
    if (!player.playing)
      grid.current?.querySelectorAll<HTMLElement>("[data-on]").forEach((c) => {
        c.dataset.here = "false";
      });
  }, [player.playing]);
  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (
        e.repeat ||
        e.altKey ||
        e.metaKey ||
        e.ctrlKey ||
        document.querySelector("dialog[open]") ||
        !(e.target instanceof Element) ||
        !e.target.closest(".work16") ||
        e.target.closest("input,textarea,select")
      )
        return;
      if (e.key === "Escape") player.stop();
      else if (
        e.key === "1" ||
        e.key === "2" ||
        (e.key === " " && !e.target.closest("button,a,summary"))
      ) {
        e.preventDefault();
        if (e.key === " " && player.playing) player.stop();
        else
          player.play(
            arrange(e.key === "2" ? data.pads : idea().pads),
            e.key === "2" ? "B" : "A",
            false,
          );
      }
    }
    function silence() {
      if (document.hidden) player.stop();
    }
    document.addEventListener("visibilitychange", silence);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("keydown", onKey);
      document.removeEventListener("visibilitychange", silence);
    };
  });
  useEffect(
    () => () => player.stop(),
    [desk.log?.key.profile, desk.log?.key.project],
  );
  const original = idea().pads;
  const different = original.some((v, i) => data.pads[i] !== v);
  function toggle(i: number) {
    player.stop();
    const pads = [...data.pads];
    pads[i] = pads[i] ? 0 : 1;
    replacePads(pads);
  }
  function replacePads(pads:typeof data.pads){
    player.stop(); heardMask(0); remember(data.pads);
    change(withFields({...data,pads},{blindNote:"",beatChoice:""}));
  }
  return (
    <section className="workCard">
      <h2>Thay tiếng vỗ ở ô cuối</h2>
      <p>
        Mỗi ô có bốn phách đếm đều. BPM là số phách mỗi phút. Nghe nhỏ. A là bản đầu, B
        là bản của bạn.
      </p>
      {!blind && (
        <p>
          Đếm 1, 2, 3, 4 theo tiếng trống trầm và tiếng vỗ xen nhau. Bỏ tiếng vỗ
          cuối ở B rồi so với A. Khoảng nghỉ khiến bạn muốn nghe tiếp hay dừng ở
          đây?
        </p>
      )}
      <div ref={grid} className="measure16">
        {[0, 1, 2, 3].map((bar) => (
          <div key={bar} className={bar === 3 ? "editBeat" : ""}>
            <strong>
              Ô {bar + 1} {bar === 3 && "· sửa B"}
            </strong>
            <div>
              {(bar < 3 ? original : data.pads).map((on, i) => {
                return bar < 3 ? (
                  <span key={i} data-here="false" data-on={!!on}>
                    {i + 1}
                  </span>
                ) : (
                  <button
                    key={i}
                    aria-label={"Vỗ ở phách " + (i + 1)}
                    aria-pressed={!!on}
                    data-here="false"
                    data-on={!!on}
                    onPointerDown={(e) => {
                      if (e.button === 0) toggle(i);
                    }}
                    onClick={(e) => {
                      if (e.detail === 0) toggle(i);
                    }}
                  >
                    {i + 1}
                  </button>
                );
              })}
            </div>
          </div>
        ))}
      </div>
      <small>
        Ô sáng có tiếng vỗ. Các nút ô 4 chỉ sửa B. Vạch chạy theo bản đang phát.
      </small>
      <div className="workBar">
        {["A", "B"].map((name) => (
          <button
            key={name}
            className={player.playing === name ? "action10" : ""}
            aria-pressed={player.playing === name}
            onClick={() =>
              player.play(
                arrange(name === "A" ? original : data.pads),
                name,
                false,
              )
            }
          >
            Nghe {name}
          </button>
        ))}
        <button onClick={player.stop}>Dừng</button>
        <button onClick={() => hide(!blind)}>
          {blind ? "Hiện hướng dẫn" : "Ẩn gợi ý, giữ B"}
        </button>
        <button
          onClick={() => {
            player.stop();
            if (!blind && different) replacePads(original);
            hide(!blind);
          }}
        >
          {blind ? "Hiện gợi ý" : "Đặt lại B và ẩn gợi ý"}
        </button>
      </div>
      <div className="workBar">
        {["Kick","Clap","HiHat"].map((track,i)=><button key={track} aria-pressed={!muted.includes(track)}
          disabled={muted.length===2&&!muted.includes(track)}
          onClick={()=>{player.stop();mute(muted.includes(track)?muted.filter(t=>t!==track):[...muted,track])}}>
          {["Trống trầm","Vỗ tay","Chũm chọe"][i]} · {muted.includes(track)?"tắt":"bật"}
        </button>)}
        <button aria-pressed={slow} onClick={()=>{player.stop();slowDown(!slow)}}>{slow?"72 BPM · về tốc độ gốc":"100 BPM · nghe chậm"}</button>
        <button disabled={!undo} onClick={()=>{if(undo)replacePads(undo);remember(undefined)}}>Hoàn tác</button>
        {["A","B"].map(x=><button key={x} aria-pressed={answers(data).beatChoice===x} onClick={()=>change(withFields(data,{beatChoice:x}))}>Giữ {x}{answers(data).beatChoice===x?" ✓":""}</button>)}
      </div>
      <small>Mở sổ bên dưới rồi lưu để giữ cả hai bản và lựa chọn. Lượt ẩn tên dùng đủ lớp ở tốc độ gốc.</small>
      {different && (
        <>
          <p>
            Ô 4 · phách đã đổi so với A · {moved(data)}. Nếu khó nghe, đếm đều
            qua ô 3, gõ tay ở phách đó và so khoảng nghỉ.
          </p>
          <BlindRound
            desk={desk}
            labels={["A", "B"]}
            heard={heard}
            clear={() => heardMask(0)}
            play={(i) =>
              player.play(
                groove(i ? data.pads : original),
                "blind" + i,
                false,
                [0.75, 1],
              )
            }
            stop={player.stop}
            error={player.deviceError}
            context={"Ô 4 · phách " + moved(data)}
          />
          <p>Lượt độc lập · {transfer.beat[0]}</p>
        </>
      )}
      {player.deviceError && <p role="alert">{player.deviceError}</p>}
      <p>
        {different
          ? "B đã khác A. Nghe lại ô 3 sang ô 4 ở cùng mức."
          : "Hai bản đang giống nhau. Đổi một phách ở ô 4."}{" "}
        Chưa nghe được? Kiểm tra loa mặc định của Windows hoặc thử lại sau.
      </p>
      <details>
        <summary>Làm lại từ đầu trong FL Studio</summary>
        <p>
          Chọn 100 BPM. Trong Channel Rack, bật Kick ở bước 1 và 9, Clap ở 5 và
          13, Hi-Hat ở 3, 7, 11, 15. Xếp bốn lượt trên Playlist. Chọn Make
          unique cho ô cuối rồi đổi một tiếng vỗ. Nghe ở chế độ Song.
        </p>
        <LessonLink desk={desk} id="Z01.01" />
      </details>
      <Link to="/learn/foundation">Học cùng FL Studio</Link> · <Link to="/practice/clap">Tập thêm nhịp trong trình duyệt</Link> · Bài thử
      không xác nhận kỹ năng FL Studio.
      <p><Link state={{foundationBook:desk.log?.key}} to="/learn/foundation/piece">Từ bốn ô tới bản nhạc 16 ô</Link></p>
    </section>
  );
}

const demo: [string, string, string, string, FieldList][] = [
  [
    "P06.01",
    "Trong Playlist, chọn Song và tắt lặp. Sao chép vòng nhạc thành ba vùng, bớt một lớp ở phần mở.",
    "Nghe từ trước chỗ lặp thứ hai. Nếu đoán được mọi tiếng tiếp theo, thử bỏ trống một phách.",
    "Lưu sơ đồ có mốc mở, vào ý chính và kết. Úp màn hình và gõ tay khi nghe đổi đoạn.",
    [["map", "Bố cục và mốc chuyển đoạn dự kiến"]],
  ],
  [
    "P06.04",
    "Nhân bản dự án. Giữ trống, kéo dài nốt đệm ở điệp khúc, đừng nâng cả kênh.",
    "So hai ô trước và sau khi vào điệp khúc ở độ lớn gần nhau.",
    "Ghi dấu hiệu đổi đoạn còn nghe thấy sau khi cân mức. Nếu mờ, thử rút bớt đệm trước mốc.",
    [["contrast", "Mốc và dấu hiệu tương phản"]],
  ],
  [
    "P06.08",
    "Tạo hai kết riêng, một dừng cùng nhịp và một rút trống trước nốt cuối. Chọn một và xuất toàn bài A.",
    "Nghe lại từ câu cuối đến hết đuôi vang trên WAV, không nhìn con trỏ.",
    "Lưu bản A dài 60–90 giây. Nếu đuôi cụt, kiểm vùng xuất rồi mở lại tệp.",
    [
      ["first", "Ký hiệu bản A đã lưu và cách kết"],
      ["marker", "Mốc nghe trong bản A"],
    ],
  ],
  [
    "P07.07",
    "Đóng Playlist, mở bản A. Hỏi người nghe ‘Bạn bắt đầu mất tập trung ở đâu?’ hoặc tự nghe sau khi nghỉ.",
    "Nghe lại từ hai ô trước mốc được chỉ ra. Đừng gợi ý đáp án.",
    "Ghi đúng nhận xét và nguồn. Nếu chưa có người nghe, ghi tự nghe hoặc chưa kiểm.",
    [
      [
        "source",
        "Nguồn phản hồi",
        ["Tự nghe", "Phản hồi bên ngoài do học viên nhập", "Chưa kiểm"],
      ],
      ["feedback", "Mốc và điều nghe được hoặc còn thiếu"],
    ],
  ],
  [
    "P07.08",
    "Giữ A. Lưu bản B riêng rồi thử đúng một thay đổi có thể đảo ngược tại mốc đã ghi.",
    "Cân mức, nghe cùng câu trước và sau chỉnh sửa, rồi nghe lại cả bài. Hai bản sửa bố cục có thể khác độ dài.",
    "Ghi điều được và mất. Giữ A nếu B không giúp đúng mục tiêu. Thử lại với một vòng mới mà không xem ghi chú.",
    [
      ["hypothesis", "Giả thuyết cần thử"],
      ["change", "Một thay đổi ở bản B"],
      ["choice", "Quyết định", ["Giữ A", "Giữ B", "Chưa phân biệt được"]],
      ["why", "Lý do và mốc kiểm lại"],
      ["tradeoff", "Tác dụng phụ nghe được"],
    ],
  ],
];

export function Demo({ desk }: { desk: Desk }) {
  const { data, log } = desk;
  const [guide, setGuide] = useState(true);
  const [id, what, where, check, fields] = demo[data.stage];
  const v = answers(data);
  const savedA = log?.versions.some((r) =>
    present(answers(r.data), "first", "marker"),
  );
  const missing = demo.flatMap((d, i) =>
    !present(v, ...d[4].map((x) => x[0])) ? [jobs.demo.steps[i]] : [],
  );
  return (
    <>
      <Steps desk={desk} />
      <section className="workCard">
        <small>
          Chọn chỗ đang vướng · Có thể mở bài riêng sau khi lưu nháp
        </small>
        <h2>{jobs.demo.steps[data.stage]}</h2>
        <button onClick={() => setGuide(!guide)}>
          {guide ? "Ẩn gợi ý" : "Hiện gợi ý"}
        </button>
        {guide && (
          <>
            <p>{what}</p>
            <p>
              <strong>Nghe ở đâu · </strong>
              {where}
            </p>
            <p>
              <strong>Sản phẩm và cách tự kiểm · </strong>
              {check}
            </p>
            <p>
              Ví dụ · Giữ trống và giọng như A. Ở B, tắt riêng lớp hợp âm trong
              một ô trước điệp khúc. Xuất WAV cùng phạm vi 60–90 giây. Nếu nghe
              hụt nhịp, chỉ tắt nửa ô. {transfer.demo[0]}
            </p>
          </>
        )}
        <LessonLink desk={desk} id={id} />
        <Fields desk={desk} items={fields} />
        {data.stage === 4 && (
          <Fields desk={desk} items={[["marker", "Mốc chuyển của A (m:ss)"]]} />
        )}
        {data.stage < 4 && (
          <button
            disabled={desk.busy || desk.reading}
            onClick={() => desk.save({ ...data, stage: data.stage + 1 })}
          >
            Lưu và sang bước sau
          </button>
        )}
        <p>
          {!savedA
            ? "Cần lưu phiên bản đầu và mốc nghe ở bước Kết bài."
            : missing.length
              ? "Còn thiếu ghi chú · " + missing.join(", ")
              : v.source === "Chưa kiểm"
                ? "Chưa có phản hồi để kiểm chứng lựa chọn."
                : "Đủ ghi chú tự khai. Kiểm tra lại bản xuất trước khi đưa vào Portfolio."}
        </p>
      </section>
      <Waves desk={desk} />
      <EvidencePanel desk={desk} />
    </>
  );
}
