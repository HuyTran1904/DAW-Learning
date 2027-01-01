const FL_STEPS = [
  {
    num: "1",
    title: "Mở Channel Rack (F6)",
    desc: "Quan sát 16 ô bước chia sẵn thành 4 cụm màu xen kẽ (mỗi cụm 4 ô = 1 phách).",
  },
  {
    num: "2",
    title: "Đặt Clap vào ô đầu cụm 2 & cụm 4",
    desc: "Click trái bật ô 5 và ô 13; click phải vào ô sai để xóa nhanh.",
  },
  {
    num: "3",
    title: "Bật Metronome kiểm tra bằng tai",
    desc: "Nhấn Ctrl+M và Space, đếm “1 – 2 – 3 – 4” sao cho tiếng Clap khóa khít vào nhịp 2 và 4.",
  },
] as const;

export function ClapFlGuideCard() {
  return (
    <section
      className="calm-card clpGuideCard"
      aria-label="Cách làm trong FL Studio"
    >
      <div className="clpGuideHead">
        <h3>Cách làm trong FL Studio</h3>
        <span className="clpGuideTag studioMono">Channel Rack</span>
      </div>

      <ol className="clpGuideList">
        {FL_STEPS.map((item) => (
          <li key={item.num} className="calm-subpanel clpGuideStep">
            <span className="clpGuideNum studioMono" aria-hidden="true">
              {item.num}
            </span>
            <div className="clpGuideCopy">
              <strong>{item.title}</strong>
              <p>{item.desc}</p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  );
}
