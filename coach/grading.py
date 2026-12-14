"""Evidence-driven exercises, independent of UI and model availability."""
from dataclasses import dataclass, field
import sqlite3

import numpy as np

from .audio import Report
from .history import snapshot
from .musical_analysis import transients
from .stems import summarize, timed_checks
from .grading_library import retrieve

RUBRICS = {"arrangement": "Nghe chuyển tiếp verse → chorus", "pocket": "Nghe vị trí bè so với phách",
           "lowend": "Nghe độ rõ của kick và 808"}
GENRES = ["Mainstream pop", "Pop ballad", "Synth-pop", "Electropop", "Dance-pop", "Indie pop",
          "Acoustic pop", "Contemporary R&B", "Pop R&B", "Alternative R&B", "Neo-soul", "Trap Soul",
          "Classic R&B", "Soul", "Trap", "Melodic trap"]


@dataclass
class Exercise:
    skill: str
    genres: list[str]
    goal: str
    stage: str
    market: str = ""
    language: str = ""
    bpm: float | None = None
    origin: float | None = None
    # Two intervals supplied by the learner, in verse / chorus order.
    sections: tuple[float, ...] = ()
    aligned: bool = False
    stems: dict[str, Report] = field(default_factory=dict)


def grade(conn: sqlite3.Connection, mix: Report, task: Exercise) -> dict:
    if task.skill not in RUBRICS or not task.genres or not task.goal.strip():
        raise ValueError("Chọn thể loại, kỹ năng và mục tiêu.")
    duration = len(mix.samples) / mix.rate
    measured = snapshot(mix)
    missing = "Chưa đủ dữ liệu để đánh giá"
    keep = missing + " điểm nên giữ về âm nhạc."
    if mix.peak > 0 and not mix.rail_hits:
        keep = "Giữ mức xuất A làm mốc đối chiếu. Bản có tín hiệu và bộ đo đếm được 0 mẫu chạm ngưỡng."
    limits = "Số mẫu chạm ngưỡng chỉ mô tả mức mẫu của bản xuất."
    window = None
    kind = "Số đo"
    if task.skill == "arrangement":
        priority = missing + ". Cần mốc đầu và cuối của verse và chorus do bạn xác nhận."
        action = "Trong Playlist, đặt marker cho verse và chorus rồi nhập thời gian của hai đoạn."
        check = "Nghe qua chỗ chuyển đoạn ở cùng mức âm lượng. Ghi lại khi nào bạn nhận ra hook."
        if task.sections:
            a, b, c, d = task.sections
            if not 0 <= a < b <= c < d <= duration or min((b-a)*mix.rate,(d-c)*mix.rate) < 1:
                raise ValueError("Hai đoạn cần đúng thứ tự, nằm trong WAV và dài ít nhất một mẫu.")
            values = [float(np.sqrt(np.mean(mix.samples[int(x*mix.rate):int(y*mix.rate)]**2)))
                      for x, y in ((a,b),(c,d))]
            measured.update(verse_rms=values[0], chorus_rms=values[1], sections_s=list(task.sections))
            priority = f"Verse có RMS {values[0]:.4f} FS, chorus {values[1]:.4f} FS. Nghe xem bước chuyển có phục vụ mục tiêu của bạn."
            limits += " RMS chưa cho biết hook có dễ nhớ hay chorus cần dày hơn."
            window = [c,d]
            action = "Trong Playlist, thử mute một clip đệm ngay trước chorus rồi xuất B."
    elif task.skill == "pocket":
        needs = []
        if task.bpm is None:
            needs.append("BPM")
        if task.origin is None:
            needs.append("thời gian của một phách")
        if "pulse" not in task.stems:
            needs.append("stem của bè chơi theo phách đen")
        if not task.aligned:
            needs.append("xác nhận căn lưới và cùng vùng xuất")
        priority = missing + ". Cần " + ", ".join(needs) + "."
        action = "Xuất riêng bè nhịp từ cùng điểm đầu Playlist và xác nhận các nốt dự kiến rơi vào phách đen."
        check = "Nghe A/B cùng click, sau đó tắt click và chọn vị trí hỗ trợ groove mong muốn."
        if task.aligned and "pulse" in task.stems and task.bpm and task.origin is not None:
            if not 20 <= task.bpm <= 400 or not 0 <= task.origin < duration:
                raise ValueError("Kiểm tra BPM và mốc phách trong WAV.")
            times, _ = transients(task.stems["pulse"])
            period = 60 / task.bpm
            times = times[(times >= max(0,task.origin-period/2)) & (times < duration)]
            if len(times) >= 3:
                offsets = (times-task.origin+period/2) % period-period/2
                mid = float(np.median(offsets)*1000)
                measured.update(onsets_s=times.tolist(), offsets_ms=(offsets*1000).tolist(), median_ms=mid)
                window = [float(times[0]), min(duration,float(times[2])+0.2)]
                kind = "Ước lượng"
                priority = f"{len(times)} attack ước lượng, độ lệch trung vị {mid:+.0f} ms so với phách gần nhất (+ là sau phách). Nghe độ thả của bè."
                action = "Trong Piano roll, dịch một nốt của bè gần phách hơn rồi xuất B."
            else:
                priority = missing + ". Cần ít nhất ba attack tách được trên stem."
            limits += " Bộ dò dùng khung 10 ms. Attack mềm và đảo phách làm phép đối chiếu kém tin cậy."
    else:
        needs = [f"stem {role}" for role in ("kick","808") if role not in task.stems]
        if not task.aligned:
            needs.append("xác nhận các stem cùng mốc với WAV")
        priority = missing + ". Cần " + ", ".join(needs) + "."
        action = "Trong Playlist, xuất kick và 808 từ cùng vùng chọn với bản mix."
        check = "Loop cùng đoạn A/B, nghe attack của kick và độ ngân 808 trong cả mix ở mức nghe tương đương."
        if task.aligned and {"kick","808"} <= task.stems.keys():
            stems = [summarize(name,task.stems[name]) for name in ("kick","808")]
            checks = timed_checks(stems,max_band_hz=250)
            if checks:
                hit = checks[0]
                window = [hit.start, min(duration,hit.end)]
                measured.update(shared_band=hit.band, mean_smaller_share_pct=hit.share, overlap_s=window)
                priority = f"Hai stem cùng tập trung năng lượng ở {hit.band} trong {hit.start:.2f}–{hit.end:.2f} s. Nghe xem kick có giữ được attack."
                action = "Trong Mixer, hạ riêng fader 808 một chút rồi xuất B."
            else:
                priority = "Chưa thấy cửa sổ 0,25 s đạt tiêu chí chung dải trong 20–250 Hz. Giữ cân bằng hiện tại để nghe đối chiếu."
                action = "Trong Mixer, solo kick và 808 cùng nhau rồi nghe lại trong toàn mix."
            limits += " Hai stem cùng dải chưa chứng minh masking hay sai tuning."
    if task.aligned and any(abs(len(s.samples)/s.rate-duration) > max(1/s.rate,1/mix.rate) for s in task.stems.values()):
        raise ValueError("Stem và mix phải xuất từ cùng vùng chọn và có cùng thời lượng.")
    if task.stems:
        measured["stem_levels"] = {name: snapshot(stem) for name, stem in task.stems.items()}
    if mix.peak == 0:
        keep = missing + " điểm nên giữ. WAV chỉ có mẫu bằng 0."
        priority = "Kiểm tra đường xuất âm trước khi đánh giá mục tiêu âm nhạc."
        limits = "Mix im lặng nên chưa thể nghe quan hệ giữa các bè."
        action = "Kiểm tra mute và routing đến Master trong Mixer, sau đó xuất lại cùng vùng Playlist."
        check = "Phát bản B và đo lại peak để xác nhận tín hiệu đã trở lại."
        kind, window = "Số đo", None
    evidence_terms = {"arrangement": "verse chorus hook" if task.sections else "marker",
                      "pocket": "pocket timing groove" if "median_ms" in measured else "grid timing",
                      "lowend": "808 kick balance mix" if window else "aligned stem export"}
    sources = retrieve(conn, " ".join([task.skill, task.goal, task.stage, *task.genres, evidence_terms[task.skill]]), task.skill)
    if not sources:
        raise ValueError("Chưa có tài liệu cho kỹ năng này.")
    return dict(rubric=RUBRICS[task.skill], goal=task.goal, keep=keep, priority=priority, kind=kind,
                window_s=window, measurements=measured, limitation=limits, action=action, check=check,
                next_exercise={"arrangement":"Chọn một lần hook trở lại. Ghi một chi tiết giúp bạn nhận ra nó.",
                               "pocket":"Thử vị trí của một nốt khác. Ghi lại vị trí bạn chọn sau khi tắt click.",
                               "lowend":"Chọn thêm một điểm kick vào khi 808 đang ngân. So attack khi solo và khi bật cả mix."}[task.skill],
                sources=sources)

