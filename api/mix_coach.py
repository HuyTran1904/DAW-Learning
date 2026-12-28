"""Stateless coaching. Measurements and previews come from the same bounded decode."""
from base64 import b64encode
from io import BytesIO
from math import log10
from coach.clauses14 import Clause, PatternMove, pattern_move
from coach.intent import fold, Intent, request_intent, window
from coach.acoustics import INTERPOLATION_GUARD, db, interpolated_peak
from typing import Literal

import numpy as np
import soundfile as sf
from pydantic import Field
from coach.studio_review import compatible
from coach.audio import Report, analyze, inspect_audio
from coach.mono_check import mono_measurement, weakest_mono
from .classroom import Model
from .turn36 import Conversation
from coach.guidance71 import Inference
from coach.runtime40 import Tag, Device, MODEL


from coach.gemini11 import Action, Audit
from coach.teaching11 import TeachingPlan
from coach.agent12 import Step


class ApplyPreview(Model):
    revision: str = Field(pattern=r"^[a-f0-9]{20}$")
    prompt: str = Field(min_length=1, max_length=500)


class CoachQuestion(Model):
    apply_preview: ApplyPreview | None = None
    cloud: Action | None = None
    conversation: Conversation | None = None
    question: str = Field(min_length=1, max_length=500)
    daw: Literal["", "FL Studio", "Ableton Live", "Audacity", "other"] = ""
    editor_choice: Literal["", "FL Studio", "Ableton Live", "Audacity"] = ""
    genre: str = Field(default="", max_length=60)
    goal: str = Field(default="", max_length=120)
    level: Literal["new","basic","deep"] = "new"
    symbol: str = Field(default="", max_length=8, pattern=r"^[A-Ga-g0-9#♯♭majltM]*$")
    previous: str = Field(default="",max_length=48,pattern="^[a-z0-9-]*$")
    marker: list[float] = Field(default_factory=list,max_length=2)
    tempo: float | None = Field(default=None,gt=0,le=600)
    beats: int | None = Field(default=None,ge=1,le=64)
    beat_unit: int | None = Field(default=None,ge=1,le=32)
    first_beat: float | None = Field(default=None,ge=0,le=36000)
    aligned: bool = False
    local: bool = False
    guided: bool = False
    model: Tag = MODEL
    device: Device = 'auto'
    rerank: bool | None = None
    context: Literal["studio", "ear"] = "studio"


    def pattern(self) -> PatternMove | None:
        prior=self.__dict__.get("_pattern_turn")
        if not prior or prior[0]!=self.question:
            prior=(self.question,pattern_move(self.question))
            self.__dict__["_pattern_turn"]=prior
        return prior[1]

    def clauses(self) -> tuple[Clause,...]:
        from coach.clauses14 import correction,parse
        # Cache per request only. Rewritten turns can inherit a different question.
        prior=self.__dict__.get("_parsed_turn")
        if not prior or prior[0]!=self.question:
            prior=(self.question,parse(correction(self.question)))
            self.__dict__["_parsed_turn"]=prior
        return prior[1]

    def intent(self) -> Intent:
        return request_intent(self.question,self.goal,tempo=self.tempo,beats=self.beats,
                              beat_unit=self.beat_unit,first_beat=self.first_beat)


Question = CoachQuestion


class Claim(Model):
    kind: Literal["observed","hypothesis","creative_option","unknown","procedure","explanation","verification"]
    text: str
    scope: str
    evidence: list[str]


class Observation(Model):
    algorithm: str = "audio-3.0.1"
    id: str
    metric: str
    value: float | None
    unit: str
    start: float
    end: float


class Source(Model):
    revision: str=""
    checked: str=""
    applicability: str=""
    id: str
    author: str
    title: str
    url: str
    section: str
    note: str


class RhythmGrid(Model):
    steps: int
    every: int
    accents: list[int]
    prompt: str


class VoiceScore(Model):
    melody: list[str]
    base: list[str]
    prompt: str


class ArrangementMap(Model):
    bpm: int
    bars: int
    tracks: list[str]
    peaks: list[list[int]]


class RhythmHit(Model):
    start_ms: float
    duration_ms: float
    level: float
    hz: int | None = None


class RhythmMap(Model):
    bpm: int
    hits: list[RhythmHit]


class CoachClip(Model):
    revision: str=""
    midi: str | None = None
    name: str
    wav: str
    grid: RhythmGrid | None = None
    score: VoiceScore | None = None
    harmony: list[str] | None = None
    arrangement: ArrangementMap | None = None
    rhythm: RhythmMap | None = None
    pitches: list[list[float]] | None = None


from coach.course13 import Practice


class EvidencePreview15(Model):
    intent: str
    ids: list[str]
    actions: list[str]
    facts: list[str]
    steps: list[str]
    constraints: list[str]
    goal: str
    confidence: str
    level: str
    style: str
    revision: str
    follow: str
    focus: str
    tried: list[str]
    reported: list[str]
    taught: list[str]
    basis: str


class TeacherTicket15(Model):
    id: str
    preview: EvidencePreview15


class Advice(Model):
    teacher15: TeacherTicket15 | None = None
    practice13: Practice | None = None
    cloud: Audit | None = None
    lesson11: TeachingPlan | None = None
    inference: Inference | None = None
    preview_revision: str = ''
    keep_playing: bool = False
    style_focus: int = 0
    style_solo: bool = False
    routing: str = "offline"
    retrieval: str = ""
    fallback: str = ""
    engine: str = "coach-4.0"
    song_style: str = ""
    first_song: bool = False
    conversation: Conversation | None = None
    mode: str = "Tra cứu ngoại tuyến"
    choices: list[str] = Field(default_factory=list)
    topic: str = ""
    review_topic: str = ""
    claims: list[Claim] = []
    explanation: str = ""
    reflection: str = ""
    practice: str = ""
    scope: str
    summary: str
    observations: list[Observation] = []
    limitations: list[str] = []
    next_action: str
    verify: str
    listen_window: list[float] = []
    lesson_id: str | None = None
    missing_inputs: list[str] = []
    trace12: list[Step] = []
    graph_generation: str = ""
    index_version: str = ""
    requested_model: str = ''
    placement: str = ''
    model_id: str | None = None
    sources: list[Source] = []
    demo_seconds: float | None = None
    mix_prompt: str = ""
    symbol: str = ""
    clips: list[CoachClip] = []


def clarify(reason: str, need: str) -> Advice:
    return Advice(scope="missing", summary=reason, missing_inputs=[need], next_action=need,
                  verify="Kiểm tra lại dữ liệu trước khi kết luận.")


def stable_header(data: bytes) -> bytes:
    """Remove only the creation time from our libsndfile floating WAV preview."""
    cursor=12
    while cursor+8<=len(data):
        tag=data[cursor:cursor+4]
        size=int.from_bytes(data[cursor+4:cursor+8],"little")
        if tag==b"data" or cursor+8+size>len(data):
            break
        if tag==b"PEAK" and size>=8:
            return data[:cursor+12]+bytes(4)+data[cursor+16:]
        cursor+=8+size+(size%2)
    return data


def previews(reports: list[Report], lo: float, hi: float, mono: bool) -> list[CoachClip]:
    blocks = [r.samples[round(lo*r.rate):round(hi*r.rate)] for r in reports]
    gain = .9 / max(.9, *(float(np.abs(x).max()) for x in blocks))
    clips = []
    for label, block, report in zip("ABC"[:len(reports)], blocks, reports, strict=True):
        versions = [(label+" · Gốc", block)]
        if mono:
            versions.append((label+" · Mono", np.repeat(block.mean(axis=1, keepdims=True), 2, axis=1)))
        for name, samples in versions:
            buf = BytesIO()
            sf.write(buf, samples*gain, report.rate, format="WAV", subtype="FLOAT")
            clips.append(CoachClip(name=name, wav=b64encode(stable_header(buf.getvalue())).decode("ascii")))
    return clips


def measure(q: Question, a: bytes, b: bytes, start: float, duration: float | None) -> Advice:
    intent = q.intent()
    if intent.clarify:
        return clarify(intent.clarify, "Ghi rõ một khoảng giây từ đầu tệp.")
    if not a:
        return clarify("Chưa có số đo của bài.", "Chọn WAV A và đo đoạn cần nghe.")
    if b and not q.aligned:
        return clarify("Chưa xác nhận cùng mốc.", "Xuất A và B từ cùng vị trí, cùng tempo, giữ khoảng lặng đầu.")
    info = inspect_audio(a)
    if b and abs(inspect_audio(b).seconds-info.seconds)>1e-5:
        return clarify("Thời lượng A và B khác nhau.", "Xuất lại cùng vùng Playlist, không cắt đuôi.")
    if duration is None and info.needs_selection:
        return clarify("Bản dài cần chọn đoạn.", "Chọn Từ giây và Độ dài rồi bấm Đo đoạn.")
    if intent.time:
        try:
            start,duration=window(intent.time,start,duration if duration is not None else info.seconds-start,info.rate)
        except ValueError as exc:
            return clarify(str(exc), "Chọn lại mốc nằm trong đoạn đã đo.")
        if not intent.skill:
            return clarify("Chưa rõ đặc điểm cần đo.", "Nêu vấn đề như mono hoặc đỉnh mẫu.")
    reports = [analyze(raw, start=start, duration=duration) for raw in (a,b) if raw]
    r = reports[0]
    start = r.source_start
    length = len(r.samples)/r.rate
    end = start+length
    if any(abs(x.source_start-start)>1e-5 or abs(len(x.samples)/x.rate-length)>1e-5 for x in reports):
        return clarify("Cửa sổ lệch mẫu.", "Xuất cùng sample rate và cùng mốc bắt đầu.")
    if b:
        other=reports[1]
        if r.rate==other.rate:
            valid=compatible(r.samples,other.samples)
        else:
            from scipy.signal import resample_poly
            from math import gcd
            g=gcd(r.rate,other.rate)
            if max(r.rate,other.rate)//g>2048:
                return clarify("Tỷ lệ lấy mẫu không phù hợp.","Xuất lại A và B cùng sample rate.")
            valid=compatible(r.samples,resample_poly(other.samples,r.rate//g,other.rate//g,axis=0))
        if not valid:
            return clarify("Không xác nhận được cùng nội dung tại mốc A.","Kiểm tra độ trễ, khoảng lặng đầu và bản xuất. Thay đổi lớn cũng có thể làm đối chiếu thất bại.")
    if not r.peak:
        result = clarify("Đoạn A im lặng.", "Kiểm tra mute và đường từ Insert đến Master rồi xuất lại.")
        result.lesson_id = "signal_flow"
        result.limitations.append("Chỉ đo vùng đã chọn. Chưa biết đây là khoảng nghỉ chủ ý hay lỗi đường tín hiệu.")
        result.verify = "Phát cùng vùng ở chế độ Song, xem đồng hồ Master rồi xuất lại và đo cùng mốc."
        result.observations.append(Observation(id="A.peak",metric="Đỉnh mẫu",value=0.,unit="FS",start=start,end=end))
        return result
    if any(term in fold(q.question) for term in ("dinh pho","pho welch","spectral peak","tan so manh nhat")):
        if any(cue in fold(q.question) for cue in ("hai dinh","2 dinh","chi tiet")):
            from coach.audio import tonal_peaks
            count=2 if "hai dinh" in fold(q.question) or "2 dinh" in fold(q.question) else 1
            detail=Advice(scope="spectrum",lesson_id="spectrum",summary="Cực đại phổ trên vùng chọn ổn định.",
                limitations=[f"Cửa sổ Hann, bước {1/length:.3g} Hz. Chỉ xét đỉnh cách nhau ít nhất ba ô phổ và không thấp hơn 20 dB so với cực đại. Một nguồn có thể có nhiều họa âm."],
                next_action="Lặp cùng đoạn và so vị trí các đỉnh trên EQ của Insert.",
                verify="Đổi độ dài vùng đo rồi kiểm xem các đỉnh có còn ở cùng tần số không.")
            for label,x in zip("AB",reports):
                try:
                    peaks=tonal_peaks(x,count)
                except ValueError as exc:
                    return clarify(str(exc),"Chọn đoạn ngắn giữ nguyên âm.")
                if len(peaks)<count:
                    return clarify("Chưa tách được đủ đỉnh phổ trên đoạn này.","Chọn đoạn ổn định dài hơn rồi thử lại.")
                for i,hz in enumerate(peaks,1):
                    detail.observations.append(Observation(algorithm="hann-13",id=f"{label}.peakHz{i}",metric=f"{label} · Đỉnh phổ {i}",
                        value=hz,unit="Hz",start=start,end=end))
            return detail
        result=Advice(scope="welch",lesson_id="spectrum",summary="Đỉnh phổ Welch của đoạn đang chọn.",
            limitations=["Đỉnh có thể là họa âm. Chưa xác định được cao độ cơ bản, nguồn âm hay mức EQ cần chỉnh."],
            next_action="Trong Mixer, solo từng Insert ở mức nhỏ và đối chiếu cùng đoạn trong Fruity Parametric EQ 2.",
            verify="Xuất lại từ cùng mốc, giữ nguyên mức và so cả tần số lẫn mật độ công suất.")
        for label,x in zip("AB",reports):
            if not x.peak:
                return clarify("Một bản im lặng.", "Kiểm tra mute và xuất lại cùng mốc.")
            i=int(np.argmax(x.power))
            for key,name,value,unit in (("hz","Đỉnh phổ",x.frequencies[i],"Hz"),
                                       ("density","Mật độ công suất",10*np.log10(max(x.power[i],1e-16)),"dB/Hz")):
                result.observations.append(Observation(id=label+"."+key,metric=label+" · "+name,
                    value=float(value),unit=unit,start=start,end=end))
        return result
    topic = intent.skill
    # Reuse the analyzer's guarded interpolation over the exact decoded selection.
    interpolated = [interpolated_peak(x.samples) for x in reports] if intent.interpolated else []
    weakest = None
    if topic == "mono" and intent.time:
        try:
            weakest = mono_measurement(r,[0.,length])
        except ValueError as exc:
            return clarify(str(exc),"Chọn đoạn stereo có tiếng.")
    elif topic not in {"peak","level","bass"}:
        weakest = weakest_mono(r)
    if topic not in {"peak","level","mono","bass"}:
        topic = "mono" if weakest and (weakest["cancelled"] or weakest["mono_delta_db"] < -6) else "peak"
    lo,hi = 0.,length if intent.time else min(3.,length)
    if topic == "mono":
        if not weakest:
            return clarify("Không có cửa sổ stereo đủ tín hiệu.", "Xuất WAV stereo có tiếng dài ít nhất 0,5 giây.")
        lo,hi = weakest["window_s"]
        result = Advice(scope=topic, lesson_id="stereo_width",
            summary="Hai kênh trái và phải triệt tiêu hoàn toàn khi cộng. Chỉ đoạn này của A im khi gộp mono." if weakest["cancelled"]
            else "So mức hiệu dụng (RMS) khi gộp mono ngay tại đoạn đã hỏi." if intent.time else "Tổng quan · Nghe đoạn có tỷ lệ RMS mono so với stereo thấp nhất trong các cửa sổ đã kiểm tra.",
            next_action="Trong Mixer, xoay Stereo separation của Insert sang hết phải để thử mono rồi trả về ban đầu.",
            limitations=[("Chỉ đo đoạn đã hỏi." if intent.time else "Tổng quan · Quét cửa sổ 0,5 s đủ tín hiệu.")+" Không xác định được plugin hay track gây ra từ bản mix."],
            verify="So gốc và mono ở cùng hệ số phát. Tắt thử một hiệu ứng mở rộng stereo rồi xuất B.")
    elif topic == "bass":
        result = Advice(scope=topic,lesson_id="spectrum", summary="Tỷ lệ năng lượng trầm của cả đoạn không chứng minh bass che kick.",
            limitations=["Phổ Welch gộp các nguồn, không tách từng nhạc cụ."],
            next_action="Đưa hai stem (bè riêng) kick và bass vào hai Insert trong Mixer. Solo lần lượt rồi bật cả hai.",
            verify="So cùng nhịp và mức phát, chú ý đầu kick khi thêm bass.",missing_inputs=["Stem kick và bass cùng mốc, kèm nhịp cần nghe."])
    elif interpolated:
        amplitude, frame, channel = interpolated[0]
        t = frame / (4 * r.rate)
        if not intent.time:
            lo = max(0., min(t - .5, length - 1.))
            hi = min(length, lo + 1.)
        result = Advice(
            scope="peak", topic="intersample", lesson_id="mastering",
            summary=(f"Đỉnh nội suy 4× của A ước tính {20*log10(amplitude):.2f} dBFS "
                     f"ở {start+t:.5f} s, kênh {channel+1}. Đỉnh mẫu là {20*log10(r.peak):.2f} dBFS."),
            limitations=["Nội suy 4× trên đoạn đã chọn, chưa hiệu chuẩn theo chuẩn đo true peak. "
                         "Biên đoạn và bộ lọc có thể ảnh hưởng kết quả. Chưa thể kết luận có méo nghe được."],
            next_action="Trong FL Studio, giữ nguyên mức các Insert và thử giảm mức ra trên bản sao của dự án.",
            verify="Xuất lại cùng vùng Playlist. Đo hai bản bằng cùng một đồng hồ true peak sau limiter và nghe ở mức đã cân.",
        )
        edges = []
        for label, report, (peak, position, _) in zip("AB", reports, interpolated):
            if peak and position < 4 * INTERPOLATION_GUARD:
                edges.append(label + " sát đầu")
            elif peak and position >= 4 * (len(report.samples) - INTERPOLATION_GUARD):
                edges.append(label + " sát cuối")
        if edges:
            result.verify = (
                "Đỉnh nội suy của " + ", ".join(edges) + " đoạn đo. "
                "Thử mở rộng vùng đo về phía đó và so lại cùng mốc. "
                "Nếu đã hết tệp, xuất thêm khoảng lặng ở phía tương ứng. " + result.verify
            )
    elif topic == "peak":
        t = r.peak_location[0]/r.rate
        if not intent.time:
            lo = max(0.,min(t-0.5,length-1.))
            hi = min(length,lo+1.)
        at_limit = bool(r.rail_hits or r.peak >= 1.)
        level = f"{20*log10(r.peak):.2f}"
        if level=="-0.00":
            level="sát 0"
        result = Advice(scope=topic, lesson_id="gain_staging",
            summary=f"Đỉnh mẫu A đạt {level} dBFS lần đầu ở {start+t:.3f} s.",
            limitations=["Đỉnh mẫu không phải đỉnh nội suy và không chứng minh méo nghe được.",
                         "Bản xuất không cho biết mức tín hiệu tại từng plugin trước Master."],
            next_action=("Kiểm tra đồng hồ Insert và Master ở mốc này. Nếu tín hiệu quá tải, thử giảm gain trước tầng đó trên bản sao."
                         if at_limit else "Giữ nguyên gain và nghe quanh mốc này trong Playlist. Kiểm tra đồng hồ Insert nếu nghe thấy tiếng vỡ."),
            verify="Xuất lại đúng vùng, cân mức nghe A/B và so tiếng vỡ tại cùng mốc trước khi quyết định chỉnh gain.")
    else:
        result = Advice(scope=topic,lesson_id="mastering",summary="LUFS ước tính độ lớn cảm nhận. RMS mô tả mức hiệu dụng.",
            limitations=["Đo trên đoạn đã chọn. LUFS có thể không xác định nếu quá ngắn hoặc dưới ngưỡng. Không có đích chung cho mọi bài."],
            next_action="Kiểm tra Master trong Mixer và đối chiếu yêu cầu nơi phát hành.",verify="Cân độ lớn khi nghe và so độ rõ của giọng.")
    for index, (label, x) in enumerate(zip("AB", reports)):
        def add(key: str, name: str, value: float | None, unit: str) -> None:
            local = topic=="mono"
            result.observations.append(Observation(id=label+"."+key,metric=label+" · "+name,value=value,unit=unit,
                start=start+lo if local else start,end=start+hi if local else end))
        if topic=="mono":
            try:
                values = mono_measurement(x,[lo,hi])
            except ValueError:
                return clarify("B không đủ tín hiệu stereo tại mốc A.", "Kiểm tra bản B và căn lại mốc.")
            add("stereo","RMS stereo",values["stereo_rms"],"FS")
            add("mono","RMS mono",values["mono_rms"],"FS")
        elif topic=="bass":
            for band in list(x.bands)[:2]:
                add(band,band,x.bands[band],"%")
        elif topic=="peak":
            add("peak","Đỉnh mẫu",db(x.peak),"dBFS")
            if interpolated:
                add("interpolated", "Đỉnh nội suy 4× (ước tính)", db(interpolated[index][0]), "dBFS")
        else:
            add("level","Độ lớn tích hợp",x.lufs,"LUFS")
            add("rms","RMS",20*log10(x.rms) if x.rms else None,"dBFS")
    result.listen_window=[start+lo,start+hi]
    result.clips=previews(reports,lo,hi,topic=="mono")
    if b:
        result.verify+=" Bạn thích bản nào? Chênh lệch kỹ thuật không quyết định chất lượng."
    return result
