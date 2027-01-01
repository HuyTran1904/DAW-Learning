import { useState } from "react";
import { Link, NavLink, useParams, useSearchParams } from "react-router-dom";
import { selected, jobs } from "./work16";
import "./styles/foundation.css";
import { Degree, Topics } from "./FoundationSound";
import { Practice } from "./FoundationPractice";
import { Piece } from "./FoundationPiece";
import { useFoundationBook } from "./FoundationBook";
import { FoundationPath } from "./FoundationPath";
import { VoicingLab } from "./VoicingLab";
import {ProductionRoom} from "./ProductionStudio"

const route = "/learn/foundation";
const steps = [
  [
    "Z01.01",
    "Nghe nhỏ rồi dừng",
    "Hạ mức máy. Trong Options → Audio settings, chọn đầu ra đang dùng. Tìm Stop trước khi bật Metronome và Play. Nghe tiếng đếm rồi dừng, tắt Metronome.",
  ],
  [
    "Z01.03",
    "Chọn một tiếng",
    "Trong Browser → Packs, thử một tiếng kick ở mức nhỏ. Kéo vào Channel Rack. Ghi nhớ tên để tìm lại.",
  ],
  [
    "Z01.05",
    "Đặt lần gõ đầu tiên",
    "Chọn Pattern trống. Bật bước đầu của hàng kick trong Channel Rack. Chọn PAT rồi Play. Tắt bước đó, kiểm tra tiếng biến mất rồi bật lại.",
  ],
  [
    "Z01.06",
    "Đặt đoạn nhạc",
    "Chọn Pattern vừa tạo. Dùng Draw đặt nó ở đầu Playlist. Chuyển sang SONG, nghe từ đầu. Chép thêm ba lần để có bốn ô.",
  ],
  [
    "Z01.09",
    "Mở lại bản đã lưu",
    "File → Save as, đặt tên riêng trong thư mục thử. Mở lại bằng File → Open. Nghe từ ô đầu đến hết ô cuối trước khi tạo bản sửa.",
  ],
  [
    "Z02.09",
    "Kiểm bản xuất",
    "Khi đoạn đã phát đúng ở SONG, dùng File → Export → Wave file, chọn Full song. Mở WAV ngoài dự án và kiểm tiếng đầu, giữa và đuôi.",
  ],
];
function Start() {
  const [params, set] = useSearchParams();
  const step = Math.max(
    0,
    steps.findIndex((x) => x[0] === params.get("step")),
  );
  const [id, title, action] = steps[step];
  const [daw, d] = useState(""),
    [music, m] = useState("");
  return (
    <>
      <section>
        <small>10–15 phút · Tự kiểm trong FL Studio</small>
        <h2>
          {step + 1} / {steps.length} · {title}
        </h2>
        <p>{action}</p>
        <div className="fd-row">
          <button
            disabled={!step}
            onClick={() => set({ step: steps[step - 1][0] })}
          >
            Trước
          </button>
          {step + 1 < steps.length ? (
            <button
              className="fd-primary"
              onClick={() => set({ step: steps[step + 1][0] })}
            >
              Bước tiếp
            </button>
          ) : (
            <Link to="/learn/self/Z02.10">Tự cứu một phiên</Link>
          )}
          <Link to={"/learn/self/" + id}>Mở bài chi tiết · {id}</Link>
        </div>
        <details>
          <summary>Mất tiếng ở bước này?</summary>
          <p>
            Vạch đứng yên? Kiểm tra Play. Vạch chạy nhưng Master im? Nghe thử
            nguồn, đối chiếu PAT với SONG, kiểm kênh bị tắt. Master nhảy? Kiểm
            đầu ra Windows và FL ở mức nhỏ.
          </p>
          <Link to="/learn/self/Z01.08">
            Thử chẩn đoán rồi dùng Alt + ← quay về
          </Link>
        </details>
        <h3>Chưa có FL Studio?</h3>
        <Link to="/learn/try">Bốn ô nhịp · bỏ một tiếng vỗ rồi nghe lại</Link>
      </section>
      <aside>
        <h2>Thử sức · Chọn đường học</h2>
        <label>
          Đã vẽ Pattern nhưng Playlist im. Cần nghe cả bài ở chế độ nào?
          <select value={daw} onChange={(e) => d(e.target.value)}>
            <option value="">Chọn…</option>
            <option>PAT</option>
            <option>SONG</option>
          </select>
        </label>
        <label>
          Từ Mi lên Fa tự nhiên cách mấy bán âm?
          <select value={music} onChange={(e) => m(e.target.value)}>
            <option value="">Chọn…</option>
            <option>2</option>
            <option>1</option>
          </select>
        </label>
        {daw && music && (
          <div role="status">
            <p>
              {daw === "SONG"
                ? "Đúng chế độ nghe Playlist."
                : "PAT chỉ chạy mẫu đang chọn."}{" "}
              {music === "1"
                ? "Đúng, hai phím kề nhau."
                : "Không có phím đen giữa Mi và Fa."}
            </p>
            <Link
              to={
                "/learn/self/" +
                (daw !== "SONG"
                  ? "Z01.06"
                  : music !== "1"
                    ? "F02.03"
                    : "F03.01")
              }
            >
              {daw !== "SONG"
                ? "Tập đưa Pattern vào Playlist"
                : music !== "1"
                  ? "Tìm bán âm trên phím đàn"
                  : "Thử dựng hợp âm ba"}
            </Link>
          </div>
        )}
        <p>Gợi ý này không tính điểm. Có thể đổi đường học bất cứ lúc nào.</p>
      </aside>
    </>
  );
}
export default function Foundation() {
  const { tab = "start" } = useParams();
  const current = selected();
  const session = useFoundationBook();
  return (
    <div className="fd">
      <nav>
        <strong>Nền tảng</strong>
        <NavLink end to={route}>
          Buổi đầu
        </NavLink>
        <NavLink to={route + "/sound"}>Nghe thử</NavLink>
        <NavLink to={route + "/path"}>Sáu chặng</NavLink>
        <NavLink to={route + "/keys"}>Phòng phím</NavLink>
        <NavLink to={route + "/degree"}>Hợp âm theo bậc</NavLink>
        <NavLink to={route + "/practice"}>Tự luyện</NavLink>
        <NavLink to={route + "/piece"}>Bản 16 ô</NavLink>
        <NavLink to={route + "/production"}>Sản xuất</NavLink>
        <Link
          to="/learn/self"
          state={{ resumeStudy: true, book: session.book }}
        >
          Mục lục
        </Link>
        <Link to={current ? jobs[current.kind].url : "/learn/try"}>
          Về dự án
        </Link>
      </nav>
      <div className="fd-stage" key={tab}>
        {tab === "production"? <ProductionRoom {...session}/> :tab === "keys" ? <VoicingLab key={JSON.stringify(session.book)} {...session}/> : tab === "path" ? <FoundationPath book={session.book}/> : tab === "piece" ? (
          <Piece {...session} />
        ) : tab === "practice" ? (
          <Practice {...session} />
        ) : tab === "degree" ? (
          <Degree book={session.book} />
        ) : tab === "sound" ? (
          <Topics book={session.book} />
        ) : (
          <Start />
        )}
      </div>
    </div>
  );
}
