"""Evidence-driven exercises, independent of UI and model availability."""
from dataclasses import dataclass, field
import sqlite3

import numpy as np

from .audio import Report
from .pocket import choose_beats, remeasure
from .lesson_search import normalize
from .acoustics import db, interpolated_peak
from .history import snapshot
from .harmony import sustained_triad
from .musical_analysis import transients, pitch_contour, score_intervals
from .stems import summarize, timed_checks
from .genre_checks import listening_checks
from .grading_library import retrieve
from .mono_check import weakest_mono, describe_mono
from .sound_checks import sound_measurement, sound_text

RUBRICS = {"arrangement": "Nghe chuyển tiếp verse → chorus", "pocket": "Nghe vị trí bè so với phách",
           "lowend": "Nghe độ rõ của kick và 808",
           "vocal": "Nghe cân bằng giọng chính và bè đôi",
           "voicing": "Nghe cách xếp ba nốt hợp âm",
           "melody": "Đối chiếu giai điệu đơn âm với MIDI",
           "mastering": "Kiểm tra đỉnh và độ động của bản master",
           "mixing": "Nghe độ hụt khi chuyển stereo sang mono",
           "selection": "Chọn âm cho bè chính",
           "design": "Thiết kế âm thanh · Đầu và đuôi nốt"}
RECHECK_SKILLS = ("pocket", "lowend", "vocal", "voicing", "melody", "selection", "design")
STEM_LABELS = {"pocket": {"pulse": "Bè chơi theo phách đen"},
               "selection": {"patch": "Nhạc cụ cần chọn âm"},
               "design": {"patch": "Nhạc cụ cần chỉnh envelope"},
               "lowend": {"kick": "Kick", "808": "808"},
               "vocal": {"lead": "Giọng chính", "double": "Bè đôi"},
               "voicing": {"keys": "Đàn chơi hợp âm ba"},
               "melody": {"solo": "Giai điệu đơn âm"}}
GENRES = ["Mainstream pop", "Pop ballad", "Synth-pop", "Electropop", "Dance-pop", "Indie pop",
          "Acoustic pop", "Contemporary R&B", "Pop R&B", "Alternative R&B", "Neo-soul", "Trap Soul",
          "Classic R&B", "Soul", "Trap", "Melodic trap", "V-Pop", "Ballad"]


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
    chord_start: float = 0.
    note_start: float = 0.
    notes: list[tuple[float, float, int]] = field(default_factory=list)
    midi_voice: str = ""


def melody_scores(stem: Report, notes: list[tuple[float, float, int]]) -> list[dict]:
    """Only compare complete notes with at least five frames and half the duration voiced."""
    duration = len(stem.samples)/stem.rate
    scores = score_intervals(pitch_contour(stem), notes)
    return [s for s in scores if s["in_pitch_range"] and 0 <= s["start_s"] < s["end_s"] <= duration
            and s["voiced_frames"] >= max(5, (s["end_s"]-s["start_s"])/.064)]


def vocal_window(lead: Report, double: Report, start: float | None = None) -> tuple[float, float, float] | None:
    """Find the half-second where the quieter of two active stems is strongest."""
    count = min(len(s.samples)*2//s.rate for s in (lead, double))
    if not count:
        return None
    levels = []
    for stem in (lead, double):
        edges = np.arange(count+1)*stem.rate//2
        power = np.mean(stem.samples[:edges[-1]]**2, axis=1)
        rms = np.sqrt(np.add.reduceat(power, edges[:-1])/np.diff(edges))
        levels.append(rms)
    common = np.minimum(*levels)
    active = (levels[0] >= max(.001, .05*levels[0].max())) & (levels[1] >= max(.001, .05*levels[1].max()))
    if not active.any():
        return None
    if start is None:
        i = int(np.argmax(np.where(active, common, 0)))
    else:
        i = round(start*2)
        if not 0 <= i < count or i/2 != start or not active[i]:
            return None
    return i/2, float(levels[0][i]), float(levels[1][i])


def section_contrast(values: dict) -> float | None:
    """Signed difference in whole-section RMS, undefined for silent sections."""
    verse, chorus = values["verse_rms"], values["chorus_rms"]
    if min(verse, chorus) <= 0:
        return None
    return float(20*(np.log10(chorus) - np.log10(verse)))


def lowend_levels(stems: dict[str, Report], window: list[float]) -> dict:
    """Compare whole-signal fader levels over one fixed interval, independent of where B peaks."""
    start, end = window
    levels = {}
    for name in ("kick", "808"):
        report = stems[name]
        part = report.samples[round(start*report.rate):round(end*report.rate)]
        rms = float(np.sqrt(np.mean(part**2))) if len(part) else 0.
        if rms < .0001:
            raise ValueError(f"Stem {name} dưới −80 dBFS RMS tại mốc A. Kiểm tra mute và vùng xuất.")
        levels[name] = float(20*np.log10(rms))
    return dict(window_s=window, kick_dbfs=levels["kick"], bass_dbfs=levels["808"],
                bass_minus_kick_db=levels["808"] - levels["kick"])


def recheck_stems(skill: str, window: list[float], mix: Report, stems: dict[str, Report],
                  target: int | None = None, *, reference: dict | None = None) -> dict:
    """Compare the exact region chosen on A, even when B has a louder passage elsewhere."""
    if skill not in RECHECK_SKILLS or set(stems) != set(STEM_LABELS[skill]):
        raise ValueError("Cần đủ stem B cho kỹ năng đã chọn.")
    length = len(mix.samples)/mix.rate
    start, end = window
    if not 0 <= start < end <= length or any(abs(len(s.samples)/s.rate-length) > max(1/mix.rate, 1/s.rate)
                                             for s in stems.values()):
        raise ValueError("B và các stem B phải cùng thời lượng và chứa trọn đoạn đã chọn trên A.")
    if mix.peak == 0:
        raise ValueError("Mix B im lặng. Kiểm tra đường xuất âm.")
    if skill == "pocket":
        return remeasure(stems["pulse"], window, reference)
    if skill == "lowend":
        return lowend_levels(stems, window)
    if skill in ("selection", "design"):
        return sound_measurement(skill, stems["patch"], window)
    if skill == "melody":
        if target is None:
            raise ValueError("Thiếu nốt MIDI của A.")
        notes = melody_scores(stems["solo"], [(start, end, target)])
        if not notes:
            raise ValueError("B chưa đủ khung cao độ tại nốt đã chọn trên A.")
        return dict(window_s=window, **notes[0])
    if skill == "vocal":
        hit = vocal_window(stems["lead"], stems["double"], start)
        if hit is None:
            raise ValueError("Tại mốc A, hai stem B chưa cùng đủ mức để so sánh.")
        _, lead, double = hit
        return dict(window_s=window, lead_rms=lead, double_rms=double,
                    double_minus_lead_db=float(20*np.log10(double/lead)))
    keys = stems["keys"]
    chord = sustained_triad(keys, start, end)
    if chord is None or len(chord.notes) != 3:
        raise ValueError("Chưa nhận ra ba nốt ổn định của B tại mốc A. Kiểm tra lại bằng Piano roll.")
    return dict(window_s=window, chord_midi=list(chord.notes), span_semitones=chord.notes[-1]-chord.notes[0])


def master_metrics(report: Report) -> dict:
    amplitude, frame, channel = interpolated_peak(report.samples)
    return dict(peak_4x_dbfs=db(amplitude), peak_4x_s=frame/(4*report.rate) if amplitude else None,
                peak_channel=channel+1 if amplitude else None,
                crest_db=db(report.peak/report.rms) if report.rms else None)


def grade(conn: sqlite3.Connection, mix: Report, task: Exercise) -> dict:
    if task.skill not in RUBRICS or not task.genres or not task.goal.strip():
        raise ValueError("Chọn thể loại, kỹ năng và mục tiêu.")
    duration = len(mix.samples) / mix.rate
    if task.aligned and any(abs(len(s.samples)/s.rate-duration) > max(1/s.rate,1/mix.rate) for s in task.stems.values()):
        raise ValueError("Stem và mix phải xuất từ cùng vùng chọn và có cùng thời lượng.")
    measured = snapshot(mix)
    missing = "Chưa đủ dữ liệu để đánh giá"
    keep = missing + " điểm nên giữ về âm nhạc."
    if mix.peak > 0 and not mix.rail_hits:
        keep = "Giữ mức xuất A làm mốc đối chiếu. Bản có tín hiệu và bộ đo đếm được 0 mẫu chạm ngưỡng."
    limits = "Số mẫu chạm ngưỡng chỉ mô tả mức mẫu của bản xuất."
    window = None
    negative_check = False
    kind = "Số đo"
    if task.skill in ("selection", "design"):
        selecting = task.skill == "selection"
        priority = missing + ". Cần stem nhạc cụ riêng, mốc đầu nốt và xác nhận cùng vùng xuất."
        action = "Xuất riêng nhạc cụ từ cùng vùng Playlist với mix và chọn đầu một nốt tách biệt."
        check = ("Nghe cùng câu A/B khi cân mức. Solo nhạc cụ rồi bật lại phần đệm, kiểm tra độ rõ của bè chính."
                 if selecting else "Giữ độ dài MIDI, nghe từ đầu nốt đến nốt kế tiếp. So độ ngân và khoảng nghỉ ở A/B.")
        limits += (" Tỷ lệ phổ phụ thuộc cao độ và EQ. Cần nghe trong toàn mix để chọn âm phù hợp."
                   if selecting else " Độ dài MIDI, reverb và nốt kế tiếp có thể đổi mức đuôi. Phép đo không suy ra núm release.")
        if task.aligned and "patch" in task.stems:
            span = [task.note_start, task.note_start+.5]
            if span[1] > duration:
                raise ValueError("Mốc đầu nốt cần cách cuối mix ít nhất 0,5 giây.")
            try:
                metrics = sound_measurement(task.skill, task.stems["patch"], span)
            except ValueError as exc:
                priority = f"{missing}. {exc}"
            else:
                window = span
                measured.update(metrics)
                priority = f"Ở {span[0]:.3f}–{span[1]:.3f} s, {sound_text(task.skill, metrics)}."
                action = ("Trong Channel Rack, thử một preset khác với cùng MIDI và velocity. Cân mức rồi xuất B."
                          if selecting else "Trong nhạc cụ, thay riêng Decay của envelope âm lượng. Giữ MIDI và hiệu ứng rồi xuất B.")
    elif task.skill == "mixing":
        hit = weakest_mono(mix)
        action = "Xuất WAV stereo dài từ 0,5 giây, giữ nguyên hai kênh trái và phải."
        priority = missing + ". Cần một đoạn stereo đủ mức và dài ít nhất 0,5 giây."
        check = "Đổi qua lại stereo và mono ở cùng mức phát. So giọng chính và bass tại cùng mốc trên hai bản."
        limits += (" Cộng mono bằng (L + R) / 2. Pan lệch cũng làm thay đổi RMS. "
                   "Độ hụt chưa xác định được track gây ra hoặc hiệu ứng có chủ ý.")
        if hit:
            window = hit["window_s"]
            measured["mono_check"] = hit
            priority = (f"Ở {window[0]:.2f}–{window[1]:.2f} s, đoạn có tỷ lệ RMS mono trên stereo thấp nhất "
                        f"trong các đoạn đủ mức cho kết quả {describe_mono(hit)}. Nghe xem bè nào mờ đi.")
            action = "Trong Mixer, thử bypass hiệu ứng mở rộng stereo trên một bè, giữ nguyên fader rồi xuất B."
    elif task.skill == "mastering":
        measured.update(master_metrics(mix))
        kind = "Ước lượng"
        priority = missing + ". Cần tín hiệu để đo đỉnh."
        if measured["peak_4x_s"] is not None:
            t = measured["peak_4x_s"]
            left = max(0., min(t-1., duration-2.))
            window = [left, min(duration, left+2.)]
            priority = (f"Đỉnh nội suy 4× khoảng {measured['peak_4x_dbfs']:+.2f} dBFS ở {t:.4f} s, "
                        f"kênh {measured['peak_channel']}. Đỉnh mẫu {db(mix.peak):+.2f} dBFS. "
                        "Nghe đầu âm và phần ngân quanh mốc này.")
        limits += (" Đỉnh nội suy chưa hiệu chuẩn true peak. Crest là chênh lệch giữa đỉnh mẫu và RMS toàn tệp. "
                   "Các số này chưa xác nhận có méo nghe được hay mức phù hợp để phát hành.")
        action = ("Trong Mixer, giữ nguyên vùng xuất. Nếu đang dùng Fruity Limiter, thử giảm GAIN ở LIMIT "
                  "rồi xuất B. Nếu chưa dùng limiter, thử hạ mức trước Master.")
        check = ("Nghe cùng đoạn khi cân mức, so độ sắc của đầu âm và độ ngân. "
                 "Đo lại tệp xuất bằng đồng hồ true peak độc lập.")
    elif task.skill == "arrangement":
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
            if "toi gian" in normalize(task.goal):
                check = "Cân mức A/B và nghe qua điểm vào chorus. Bản thưa hơn có giữ được hook mà bạn muốn nhấn không?"
            # Include real lead-in (possibly a bridge or silence) without splicing the song.
            measured["transition_s"] = [max(a, c-4.), min(d, c+4.)]
            window = [c, d]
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
            chosen = choose_beats(times, task.bpm, task.origin, duration)
            if chosen:
                measured.update(chosen)
                offsets = (times-task.origin+period/2) % period-period/2
                mid = float(np.median(offsets)*1000)
                measured.update(onsets_s=times.tolist(), offsets_ms=(offsets*1000).tolist(), median_ms=mid)
                window = chosen["window_s"]
                kind = "Ước lượng"
                priority = f"{len(times)} attack ước lượng, độ lệch trung vị {mid:+.0f} ms so với phách gần nhất (+ là sau phách). Nghe độ thả của bè."
                action = "Giữ A. Trong Piano roll, dịch một nốt của bè gần phách hơn, giữ tiếng và lực đánh rồi xuất B."
                aim = normalize(task.goal)
                steady = any(word in aim for word in ("bam click", "dung luoi", "sat phach", "dung phach"))
                loose = any(word in aim for word in ("giu do tre", "sau nhip", "sau phach", "giu do tha"))
                if steady != loose and "khong" not in aim.split():
                    check = ("Nghe cùng mốc với click. Bản nào khớp cú gõ hơn khi bật click và vẫn đều khi tắt click?"
                             if steady else "Nghe cùng mốc với snare và hát theo. A hay B giữ độ thả mà vẫn dễ hát theo?")
                limits += " Độ trễ có thể do cách chơi, attack hoặc mốc lưới. Trễ đều chưa đủ để kết luận sai nhịp."
            else:
                priority = missing + ". Cần ba phách liên tiếp, mỗi phách có đúng một tiếng tách được trên stem."
            limits += " Bộ dò dùng khung 10 ms. Attack mềm và đảo phách làm phép đối chiếu kém tin cậy."
    elif task.skill == "melody":
        priority = missing + ". Cần MIDI và stem đơn âm cùng mốc với mix A, có xác nhận căn chỉnh."
        action = "Xuất MIDI và stem từ cùng điểm đầu Playlist. Chọn một bè không chồng nốt."
        check = "Solo nốt trong Piano roll, nghe A/B cùng mốc và so độ lệch với ý đồ luyến của bạn."
        limits += (" Chỉ xét nốt MIDI 36–83 trọn trong bản thu với ít nhất 5 khung cao độ và khoảng nửa thời lượng có tiếng. "
                   "Máy dò có thể nhầm quãng tám. Không tính pitch bend, pedal hay chuyển tông của plugin.")
        if task.aligned and task.notes and "solo" in task.stems:
            scores = melody_scores(task.stems["solo"], task.notes)
            measured.update(midi_voice=task.midi_voice, reference_notes=len(task.notes), usable_notes=len(scores))
            if not scores:
                priority = missing + ". Chưa có nốt đủ khung cao độ. Kiểm tra dải nốt, độ dài và mốc xuất."
            else:
                note = max(scores, key=lambda s: abs(s["median_cents"]))
                window = [note["start_s"], note["end_s"]]
                if window[1] > duration:
                    raise ValueError("Nốt cần nghe vượt quá thời lượng mix A.")
                measured.update(note)
                kind = "Ước lượng"
                priority = (f"Trong {len(scores)}/{len(task.notes)} nốt đủ dữ liệu, MIDI {note['midi']} "
                            f"ở {window[0]:.2f}–{window[1]:.2f} s có độ lệch trung vị lớn nhất theo trị tuyệt đối "
                            f"({note['median_cents']:+.1f} cent, dấu cộng là cao hơn). "
                            f"{note['within_50_cents_pct']:.0f}% khung nhận ra nằm trong ±50 cent.")
                action = "Trong Playlist, thu lại riêng câu này theo nốt mẫu rồi xuất mix và stem B cùng vùng với A."
    elif task.skill == "vocal":
        priority = missing + ". Cần giọng chính và bè đôi cùng vùng xuất với mix A, có xác nhận căn mốc."
        action = "Xuất riêng hai giọng từ cùng vùng Playlist, giữ mức fader và tắt chuẩn hóa riêng từng stem."
        check = "So A/B cân mức ở cùng một từ. Nghe độ rõ phụ âm và độ dày khi bật rồi tắt bè đôi."
        limits += " RMS của hai stem trong cùng nửa giây chưa cho biết lời có bị che hay hai giọng có hát cùng chữ."
        if task.aligned and {"lead", "double"} <= task.stems.keys():
            hit = vocal_window(task.stems["lead"], task.stems["double"])
            if hit is None:
                priority = missing + ". Chưa có đoạn 0,5 giây đủ mức ở cả hai stem. Kiểm tra mute và điểm vào của bè."
            else:
                start, lead, double = hit
                delta = float(20*np.log10(double/lead))
                window = [start, min(start+.5, duration)]
                measured.update(lead_rms=lead, double_rms=double, double_minus_lead_db=delta,
                                vocal_window_s=window)
                priority = (f"Ở {start:.2f}–{window[1]:.2f} s, RMS bè đôi so với giọng chính là {delta:+.1f} dB. "
                            "Nghe xem bè đôi có làm đổi độ rõ của lời.")
                action = "Trong Mixer, thử hạ riêng bè đôi 2 dB và xuất B từ cùng vùng Playlist."
    elif task.skill == "voicing":
        priority = missing + ". Cần stem đàn riêng và xác nhận căn mốc với mix A."
        action = "Xuất riêng đàn, chọn mốc trong phần giữ đều của hợp âm ba trưởng hoặc thứ."
        check = "So A/B ở cùng mốc. Hát theo nốt cao nhất, sau đó bật bass và nghe lại trong toàn mix."
        limits += " Chỉ ước lượng hợp âm ba giữ đều. Họa âm mạnh, pedal hoặc nốt lướt có thể gây nhầm."
        measured["chord_start_s"] = task.chord_start
        if not 0 <= task.chord_start < duration:
            raise ValueError("Mốc hợp âm cần nằm trong mix A.")
        if task.aligned and "keys" in task.stems:
            chord = sustained_triad(task.stems["keys"], task.chord_start)
            if chord is None or len(chord.notes) != 3:
                priority = missing + ". Chọn đoạn có đúng ba nốt giữ đều ít nhất 0,6 giây."
            else:
                kind = "Ước lượng"
                window = [task.chord_start, min(duration, task.chord_start+1)]
                span = chord.notes[-1]-chord.notes[0]
                measured.update(chord_root=chord.root, chord_quality=chord.quality,
                                chord_midi=list(chord.notes), span_semitones=span)
                priority = (f"Ước lượng {chord.root} {chord.quality}, MIDI {', '.join(map(str,chord.notes))} "
                            f"từ thấp lên cao. Hai bè ngoài cách {span} bán âm. Nghe khoảng trống cho giai điệu.")
                action = "Đối chiếu ba nốt trong Piano roll, thử nâng nốt giữa một quãng tám rồi xuất B."
    else:
        needs = [f"stem {role}" for role in ("kick","808") if role not in task.stems]
        if not task.aligned:
            needs.append("xác nhận các stem cùng mốc với WAV")
        priority = missing + ". Cần " + ", ".join(needs) + "."
        action = "Trong Playlist, xuất kick và 808 từ cùng vùng chọn với bản mix."
        check = "Loop cùng đoạn A/B, nghe attack của kick và độ ngân 808 trong cả mix ở mức nghe tương đương."
        limits += " Trùng dải chưa chứng minh che lấp hoặc sai tông. Kiểm tông cần stem ngân ổn định và nốt đích."
        if task.aligned and {"kick","808"} <= task.stems.keys():
            stems = [summarize(name,task.stems[name]) for name in ("kick","808")]
            checks = timed_checks(stems,max_band_hz=250)
            if checks:
                hit = checks[0]
                window = [hit.start, min(duration,hit.end)]
                measured.update(lowend_levels(task.stems, window))
                measured.update(shared_band=hit.band, mean_smaller_share_pct=hit.share, overlap_s=window)
                priority = f"Hai stem cùng tập trung năng lượng ở {hit.band} trong {hit.start:.2f}–{hit.end:.2f} s. Nghe xem kick có giữ được attack."
                action = "Trong Mixer, hạ riêng fader 808 một chút rồi xuất B."
            else:
                negative_check = True
                priority = "Chưa thấy cửa sổ 0,25 s đạt tiêu chí chung dải trong 20–250 Hz. Giữ cân bằng hiện tại để nghe đối chiếu."
                action = "Trong Mixer, solo kick và 808 cùng nhau rồi nghe lại trong toàn mix."
            limits += " Hai stem cùng dải chưa chứng minh masking hay sai tuning."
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
                      "mastering": "mastering loudness peak limiter",
                      "mixing": "stereo mono mid utility",
                      "selection": "spectrum harmonics selection", "design": "envelope release design",
                      "vocal": "vocal doubling contrast", "voicing": "voicing harmony piano",
                      "pocket": "pocket timing groove" if "median_ms" in measured else "grid timing",
                      "lowend": "808 kick balance mix" if window else "aligned stem export"}
    if task.skill == "melody":
        sources = [row for query, domain, key in (("piano roll", "pocket", "fl-piano"),
                                                  ("vocal rhythm pitch", "arrangement", "pop-contrast"))
                   for row in retrieve(conn, query, domain, limit=10) if row["id"] == key]
    else:
        sources = retrieve(conn, " ".join([task.skill, task.goal, task.stage, *task.genres, evidence_terms[task.skill]]), task.skill)
    if not sources:
        raise ValueError("Chưa có tài liệu cho kỹ năng này.")
    if mix.peak == 0 or (window is None and not negative_check):
        confidence = "Chưa đủ bằng chứng để kết luận về mục tiêu này. Kiểm tra đầu vào trước khi sửa."
    elif negative_check:
        confidence = "Không phát hiện đoạn trùng dải theo tiêu chí đo. Vẫn cần nghe để kiểm tra độ rõ."
    elif kind == "Ước lượng":
        confidence = "Ước lượng có điều kiện. Đối chiếu lại tại mốc đã đánh dấu trước khi sửa."
    else:
        confidence = "Đo trực tiếp trên tín hiệu đã nạp. Mức phù hợp với mục tiêu cần được nghe lại."
    return dict(confidence=confidence,
                genre_checks=listening_checks(task.skill, task.genres) if window else {},
                rubric=RUBRICS[task.skill], goal=task.goal, keep=keep, priority=priority, kind=kind,
                window_s=window, measurements=measured, limitation=limits, action=action, check=check,
                next_exercise={"arrangement":"Chọn một lần hook trở lại. Ghi một chi tiết giúp bạn nhận ra nó.",
                               "mastering":"Xuất cùng đoạn ở hai mức drive. So đỉnh, LUFS và đầu âm khi nghe cân mức.",
                               "mixing":"Solo một cặp bè, kiểm tra khi cộng mono rồi bật lại toàn mix và ghi mốc khác biệt.",
                               "selection":"Thử hai âm ở một quãng tám khác. Ghi âm nào giữ rõ giai điệu khi bật phần đệm.",
                               "design":"Đổi độ dài nốt MIDI với cùng preset. So lại phần đuôi trước khi chỉnh release.",
                               "melody":"Ngân nốt đích rồi hát lại cả câu. So phần giữ nốt với chỗ luyến.",
                               "vocal":"Chọn thêm một câu khác. So độ rõ của lời khi có và khi tắt bè đôi.",
                               "voicing":"Giữ nguyên hợp âm và thử một thế đảo khác. Ghi nốt trầm và nốt cao bạn nghe thấy.",
                               "pocket":"Thử vị trí của một nốt khác. Ghi lại vị trí bạn chọn sau khi tắt click.",
                               "lowend":"Chọn thêm một điểm kick vào khi 808 đang ngân. So attack khi solo và khi bật cả mix."}[task.skill],
                sources=sources)

