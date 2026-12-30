import { Showcase } from "./Showcase17";
import { useState } from "react";
import { transfer, completed } from "./practice17";
import { valid } from "./evidence17";
import { EvidencePanel, DeliveryFiles } from "./EvidencePanel";
import { Link } from "react-router-dom";
import { saveBlob } from "./song";
import { Fields, LessonLink, Steps, Waves, type FieldList } from "./WorkParts";
import { answers, jobs, withFields, type Desk } from "./work16";
import {
  brief,
  feedback,
  requestFields,
  quoteFields,
  compareFields,
  responseFields,
  manifest,
  tests,
  criteria,
  realVoice,
  hasTake,
  blankSheet,
  outline,
  missingDelivery,
} from "./singer16";

function download(text: string, file: string) {
  saveBlob(
    new Blob([text], { type: "text/markdown;charset=utf-8" }),
    file + ".md",
  );
}

function Review({ desk, n }: { desk: Desk; n: number }) {
  const prefix = "r" + n + "_";
  const versions = desk.log?.versions.filter((v) => hasTake(v.data)) ?? [];
  const v = answers(desk.data);
  const target = versions.find(
    (r) => String(r.revision) === v[prefix + "target"],
  );
  const items: FieldList = [
    [
      prefix + "ab",
      "So A/B",
      ["Chọn A", "Chọn B", "Không phân biệt được", "Chưa thử"],
    ],
  ];
  for (const [i, title] of criteria.entries()) {
    items.push(
      [prefix + i + "score", title, ["0", "1", "2", "Chưa đủ dữ liệu"]],
      [prefix + i + "marker", "Mốc · " + title],
      [prefix + i + "note", "Ghi chú · " + title],
    );
  }
  const voice = target && realVoice(answers(target.data));
  const bad =
    target &&
    items.some(
      ([k]) =>
        k.endsWith("marker") &&
        v[k] &&
        !valid(v[k], Math.min(90, ...target.data.waves.map((w) => w.seconds))),
    );
  const complete = !bad && items.every(([k]) => !!v[k]?.trim());
  return (
    <details className="workCard">
      <summary>
        Người nghe {n} ·{" "}
        {target
          ? "Bản " +
            target.revision +
            " · " +
            (complete ? "Đã nhập phiếu, chưa xác minh" : "Phiếu nháp")
          : "Chưa nhập phiếu"}
      </summary>
      {bad && <p>Kiểm lại mốc phiếu theo m:ss trước cuối bản đã nghe.</p>}
      {target && !voice && (
        <p>
          Độ rõ lời · Chưa đủ dữ liệu vì bản được chọn chưa có giọng thật. Điểm
          riêng đã nhập chỉ giữ làm ghi chú.
        </p>
      )}
      <button onClick={() => download(blankSheet(n), "phieu-nghe-" + n)}>
        Xuất phiếu trống {n}
      </button>
      <p>
        Gửi riêng nếu được phép. Hãy để mỗi người tự nghe trước khi xem phiếu
        còn lại. 0 chưa đạt, 1 đạt một phần, 2 đạt. Nếu không có giọng thật,
        chưa đủ dữ liệu để đánh giá lời.
      </p>
      <label>
        Phiên bản được nghe · phiếu {n}
        <select
          value={target?.revision ?? ""}
          disabled={
            !!target ||
            !!desk.log?.versions
              .at(-1)
              ?.data.answers.some((a) => a.key === prefix + "target")
          }
          onChange={(e) =>
            desk.change(
              withFields(desk.data, { [prefix + "target"]: e.target.value }),
            )
          }
        >
          <option value="">Chọn bản đã lưu</option>
          {versions.map((r) => (
            <option key={r.revision} value={r.revision}>
              Bản {r.revision} ·{" "}
              {answers(r.data).versionC
                ? "C · " + answers(r.data).versionC
                : answers(r.data).take}
            </option>
          ))}
        </select>
      </label>
      {!target &&
        desk.log?.versions
          .at(-1)
          ?.data.answers.some((a) => a.key === prefix + "target") && (
          <p>
            Lưu phiếu trống trước khi chọn bản mới. Phiếu cũ nằm trong lịch sử.
          </p>
        )}
      {target && !answers(target.data).refAB && (
        <p>Chưa xác định bản đã nghe · phiếu chỉ gắn với bản ghi trong sổ.</p>
      )}
      {target && (
        <>
          <p>
            Phản hồi bên ngoài do học viên nhập · chỉ dành cho bản{" "}
            {target.revision}. Không chuyển sang bản sau.
          </p>
          <Fields desk={desk} items={items} />
          <button
            disabled={desk.dirty || desk.busy}
            onClick={() =>
              desk.change({
                ...desk.data,
                answers: desk.data.answers.filter(
                  (a) => !a.key.startsWith(prefix),
                ),
              })
            }
          >
            Tạo phiếu mới · phiếu cũ còn trong lịch sử
          </button>
        </>
      )}
    </details>
  );
}

function Portfolio({ desk, unlocked }: { desk: Desk; unlocked: boolean }) {
  const latest = desk.log?.versions.at(-1);
  const text = outline(desk.data, latest?.revision ?? 0, unlocked);
  return (
    <>
      <p>
        Tự diễn giải lại hai quyết định khi đổi ca sĩ hoặc chất liệu. Đề mới cần
        kiểm lại từ đầu. Không dùng một lần giao để kết luận thành thạo.
      </p>
      <p>
        Chỉ xuất lựa chọn có sẵn và mốc thời gian. Sổ giữ riêng câu trả lời tự
        do, báo giá, danh tính, mã tệp và phiếu nghe.
      </p>
      <pre>{text}</pre>
      <button
        disabled={!latest || desk.dirty}
        onClick={() => download(text, "portfolio-mo-phong")}
      >
        Xuất Portfolio Markdown
      </button>
      {desk.dirty && <p>Lưu phiên bản để xuất đúng bản xem trước.</p>}
      <Showcase desk={desk} />
      <Link to="/studio/portfolio"> Về Portfolio</Link>
    </>
  );
}

export function Brief({ desk }: { desk: Desk }) {
  const [guide, setGuide] = useState(true);
  const { data, log } = desk;
  const v = answers(data);
  const i = data.stage;
  const first =
    log?.versions.find((r) => String(r.revision) === v.refAB) ??
    log?.versions
      .slice()
      .reverse()
      .find(
        (row) =>
          hasTake(row.data) &&
          (!row.data.waves.length || answers(row.data).refAB),
      ) ??
    log?.versions
      .slice()
      .reverse()
      .find((row) => hasTake(row.data));
  const missing = missingDelivery(v, data.waves);
  const links = [
    ["R01.10"],
    [],
    ["A05.10"],
    ["R03.07", "R03.10"],
    ["R04.10"],
    ["R05.08"],
  ][i];
  const stepItems = [
    requestFields,
    quoteFields,
    compareFields,
    responseFields,
    manifest,
    [],
  ][i];
  const gaps = stepItems.filter(([key]) => !v[key]?.trim());
  const locked = (i === 3 || i === 4) && !first;
  return (
    <>
      <p>{brief}</p>
      <Steps desk={desk} />
      <section className="workCard">
        <small>Thực hành trên máy · Không gửi đề xuất, không nhận tiền</small>
        <h2>{jobs.brief.steps[i]}</h2>
        {!realVoice(v) && (
          <p>
            Chưa có giọng thật. Bạn có thể dùng bè chính thay thế để kiểm bố
            cục. Chưa thể kết luận về độ rõ lời hay khoảng cách giọng.
          </p>
        )}
        {locked ? (
          <p>
            Hãy so hai hướng ở bước 3, ghi đủ mốc, mức nghe, ưu điểm, đánh đổi
            và lựa chọn rồi lưu phiên bản đầu.
          </p>
        ) : (
          <>
            <button onClick={() => setGuide(!guide)}>
              {guide ? "Ẩn gợi ý" : "Hiện gợi ý"}
            </button>
            {guide && i === 0 && (
              <p>
                Phân biệt nhu cầu tập hát với phát hành. Ghi bằng ký hiệu, tránh
                tên thật và đường dẫn. Ví dụ, ai sẽ xác nhận tông và câu hát cần
                giữ?
              </p>
            )}
            {guide && i === 1 && (
              <p>
                Tách thời gian dựng bản đầu và vòng sửa. Thử đọc từ góc nhìn ca
                sĩ. Nếu chưa rõ khi nào được yêu cầu sửa, bổ sung mốc duyệt.
              </p>
            )}
            {guide && i === 2 && (
              <p>
                Lưu hai bản riêng. Giữ nguyên A. Ở B, chỉ rút lớp đệm trước điệp
                khúc. Cân mức rồi nghe từ hai ô trước điệp khúc tới chữ cuối.
                Nếu chưa cân được, đừng chọn chỉ vì bản lớn hơn.
              </p>
            )}
            {i === 3 && first && (
              <>
                <strong>Yêu cầu mô phỏng sau bản {first.revision}</strong>
                <blockquote>{feedback}</blockquote>
                {guide && (
                  <p>
                    Phân biệt cảm giác gần với tăng âm lượng. Thử giảm đuôi vang
                    ở cùng mức, nghe rõ phụ âm cuối hơn hay mất chiều sâu? Trước
                    khi hứa lịch, xem đổi tông có cần thu lại không.
                  </p>
                )}
              </>
            )}
            {guide && i === 4 && (
              <p>
                Tạo bản C riêng. Giữ giọng và nhạc cụ, chỉ rút đuôi vang ở chữ
                cuối. Nếu bị khô, hoàn tác và thử giảm một nửa mức thay đổi. So
                lại câu cần sửa và một câu khác ở cùng mức. Mở từng bản từ thư
                mục giao mới, nghe cả đầu lẫn đuôi và kiểm bản tập còn lọt giọng
                không. {transfer.brief[0]}
              </p>
            )}
            <Fields desk={desk} items={stepItems} />
            {i === 1 && (
              <details>
                <summary>Xem trước đề xuất · chỉ để tập</summary>
                {quoteFields.map(([key, label]) => (
                  <p key={key}>
                    <strong>{label}</strong> · {v[key] || "Còn thiếu"}
                  </p>
                ))}
              </details>
            )}
            {i === 4 && v.stemPlan === "Có hẹn" && (
              <Fields
                desk={desk}
                items={[
                  ["stems", "Danh sách stems đã hẹn"],
                  ["stemTest", "Mở và ghép thử stems", tests],
                ]}
              />
            )}
            {i === 4 && <DeliveryFiles desk={desk} />}
            {i === 4 && v.refC && v.after === "Giữ bản C" && (
              <button
                disabled={
                  desk.busy ||
                  desk.reading ||
                  !!v.refPack ||
                  missing.some((g) => !g.startsWith("tự kiểm lại"))
                }
                onClick={() =>
                  desk.change(withFields(data, { refPack: v.refC }))
                }
              >
                {v.refPack
                  ? "Đã tự kiểm gói giao theo C của bản " + v.refPack
                  : "Tôi đã mở lại gói giao cho C hiện tại"}
              </button>
            )}
            {i === 4 && (
              <p role="note">
                {missing.length
                  ? "Còn thiếu · " + missing.join(", ")
                  : "Đủ bảng kê do bạn tự kiểm. Chưa xác minh nội dung gói giao."}
              </p>
            )}
            {i === 5 && <Portfolio desk={desk} unlocked={!!first} />}
            {!!gaps.length && (
              <p>
                Chưa ghi · {gaps.map(([, label]) => label).join(", ")}. Có thể
                lưu nháp.
              </p>
            )}
            {i < 5 && (
              <button
                disabled={
                  desk.busy || desk.reading || (i === 2 && !hasTake(data))
                }
                onClick={() => desk.save({ ...data, stage: i + 1 })}
              >
                Lưu và sang bước sau
              </button>
            )}
          </>
        )}
        <div className="workLinks">
          {links.map((id) => (
            <LessonLink key={id} desk={desk} id={id} />
          ))}
        </div>
      </section>
      {(i === 2 || (i === 4 && !locked)) && <Waves desk={desk} />}
      {completed(data, "brief") && (
        <p>
          Đủ ghi chép vòng sửa · tự kiểm bài thực hành, kể cả bỏ C. Chưa xác
          nhận giao hàng.
        </p>
      )}
      <EvidencePanel desk={desk} />
      <div className="workCard">
        <strong>Minh chứng trong sổ</strong>
        <p>
          {log?.versions.length ?? 0} lần lưu · {data.waves.length} WAV khác nội
          dung có số đo ·{" "}
          {missing.length ? "Bảng kê chưa đủ" : "Bảng kê tự kiểm"} · Không có
          duyệt từ khách hay thanh toán.
        </p>
        <small>
          Không đếm số tệp hoặc số bản lưu thành số tác phẩm. Phiếu của từng
          người chỉ gắn với bản được chọn.
        </small>
        {[1, 2].map((n) => (
          <Review key={n} desk={desk} n={n} />
        ))}
      </div>
    </>
  );
}

export function Engagement({ desk }: { desk: Desk }) {
  const paid = desk.log?.key.kind === "paid";
  const v = answers(desk.data);
  const items = [
    ["sent", "Đã gửi đề xuất"],
    ["accepted", "Đề xuất được chấp nhận"],
    ["delivered", "Đã giao bài"],
    ["approved", "Khách chấp nhận bản giao"],
    ...(paid ? [["paid", "Đã nhận tiền"]] : []),
    ["returned", "Khách quay lại"],
  ];
  return (
    <section className="workCard">
      <h2>Mốc công việc thực tế · tự khai</h2>
      <p>
        Chỉ nhập ngày đã diễn ra. Để trống nếu chưa biết. Dùng mã dự án riêng,
        không cần tên khách hoặc số tiền. Không nhập bài mô phỏng ở đây.
      </p>
      <div className="workFields">
        {items.map(([k, label]) => (
          <label key={k}>
            {label}
            <input
              type="date"
              value={v[k] ?? ""}
              onChange={(e) =>
                desk.change(withFields(desk.data, { [k]: e.target.value }))
              }
            />
          </label>
        ))}
      </div>
      <Fields
        desk={desk}
        items={[
          [
            "deliveredVersion",
            "Bản khách đã nghe hoặc chấp nhận · ký hiệu riêng",
          ],
        ]}
      />
      <p>
        Giao bài · {v.delivered || "Chưa ghi"} / Nghiệm thu tự khai ·{" "}
        {v.approved || "Chưa ghi"} / Thanh toán ·{" "}
        {paid ? v.paid || "Chưa ghi" : "Hợp tác miễn phí"}
      </p>
    </section>
  );
}
