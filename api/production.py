"""Versioned production notebook. No media or absolute paths are stored."""
from contextlib import closing
from pathlib import Path
from datetime import datetime
from .foundation_journal import Policy
import sqlite3
import math
from uuid import uuid4
from .foundation_piece import PieceData
from .selfstudy import WaveProof
import json
from fastapi import APIRouter
from pydantic import Field, field_validator
from .classroom import Model, Conflict
from .song38 import Notebook
from .foundation import ListeningExample, line, stack, note


class PageKey(Notebook):
    lane: str = Field(pattern=r"^(theory-[0-5]|(daw-)?(pop|rap|house|final))$")


class PageWrite(PageKey):
    revision: int = Field(ge=0)
    operation: str = Field(pattern=r"^[a-f0-9-]{36}$")
    payload: str = Field(min_length=2,max_length=120000)

    @field_validator('payload')
    @classmethod
    def validate_page(cls, value: str) -> str:
        if not isinstance(json.loads(value), dict):
            raise ValueError('page')
        return value


def validate_transfer_page(body: str) -> None:
    # Imported notebooks are untrusted. Bound work before rendering any audio.
    d = json.loads(body)
    if not isinstance(d, dict) or not 2 <= len(body) <= 120000:
        raise ValueError("page")
    if d["step"] not in range(10) or d["rate"] not in (44100, 48000) or d.get("bits",24) not in (16,24):
        raise ValueError("settings")
    if d["unit"] not in ("Ô","Giây") or len(d["marks"]) != 2 or not all(
            math.isfinite(x) and 0 <= x <= 1800 for x in d["marks"]):
        raise ValueError("markers")
    if not all(isinstance(x,str) for x in d["text"].values()):
        raise ValueError("notes")
    for mix in [d["mix"]] + ([d["capture"]] if "capture" in d else []):
        piece = PieceData.model_validate(mix["piece"])
        sections = mix["sections"]
        if not 1 <= len(sections) <= 64 or any(
                type(s["bars"]) is not int or not 1 <= s["bars"] <= 128
                or type(s["from"]) is not int or not 1 <= s["from"] <= 16
                or s["shape"] not in ("full","thin","lift","break") for s in sections):
            raise ValueError("sections")
        if sum(s["bars"] for s in sections)*240 > piece.bpm*300:
            raise ValueError("duration")
        for name in ("gain","pan"):
            if len(mix[name]) != 6 or any(not -100 <= n <= 100 for n in mix[name]):
                raise ValueError(name)
        if not isinstance(mix["synth"],dict):
            raise ValueError("synth")
    for name in ("external", "reference"):
        if name in d:
            WaveProof.model_validate(d[name])
    if "cut" in d:
        cut = d["cut"]
        if not (0 <= cut.get("voice",0) <= 300 and -12 <= cut.get("duck",0) <= 0 and 0 <= cut.get("fade",0) <= 2):
            raise ValueError("voice")
        if not (0 <= cut["from"] <= 300 and 0 < cut["seconds"] <= 300):
            raise ValueError("cut")
    if "check" in d:
        c = d["check"]
        WaveProof.model_validate(c["proof"])
        if not set(c["stems"]) <= {"drums.wav","bass.wav","music.wav","voice.wav"}:
            raise ValueError("stem")
        for proof in c["stems"].values():
            WaveProof.model_validate(proof)


class PageTransfer(PageKey):
    pages: list[str] = Field(min_length=1,max_length=128)

    saved: list[str] = Field(default_factory=list,max_length=128)

    @field_validator("saved")
    @classmethod
    def timestamps(cls, dates: list[str]) -> list[str]:
        for date in dates:
            datetime.strptime(date,"%Y-%m-%d %H:%M:%SZ")
        return dates

    @field_validator("pages")
    @classmethod
    def validate_pages(cls, pages: list[str]) -> list[str]:
        try:
            for page in pages:
                validate_transfer_page(page)
        except (ValueError, AttributeError, IndexError, TypeError, KeyError, OverflowError, RecursionError) as exc:
            raise ValueError("invalid production notebook") from exc
        return pages


class PageRow(Model):
    revision: int
    saved: str
    payload: str


def inspect_work(db: sqlite3.Connection) -> int:
    count=0
    for profile,project,lane,revision,operation,body in db.execute(
            "SELECT profile,project,lane,revision,operation,body FROM production_work"):
        PageWrite(profile=profile,project=project,lane=lane,revision=revision-1,operation=operation,payload=body)
        count+=1
    return count


def create_work(db: sqlite3.Connection) -> None:
    db.execute("""CREATE TABLE IF NOT EXISTS production_work(
                profile TEXT,project TEXT,lane TEXT,revision INTEGER,operation TEXT,body TEXT,
                saved TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(profile,project,lane,revision),
                UNIQUE(profile,project,lane,operation))""")


def import_work(path: Path, item: PageTransfer) -> PageKey:
    if item.lane.startswith(("theory","daw-")) or len(item.saved)>len(item.pages):
        raise Conflict()
    file = path.with_name(path.name + ".songs.sqlite3")
    with closing(sqlite3.connect(file, timeout=4)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        create_work(db)
        # A new name also isolates unsaved browser drafts and other notebook tables.
        key = PageKey(profile=item.profile, project=f"{item.project[:38]} · sao {uuid4().hex[:12]}", lane=item.lane)
        db.executemany("""INSERT INTO production_work(profile,project,lane,revision,operation,body,saved)
                          VALUES(?,?,?,?,?,?,coalesce(?,CURRENT_TIMESTAMP))""",
                       [(key.profile,key.project,key.lane,i,str(uuid4()),body,
                         item.saved[i-1][:-1] if i<=len(item.saved) else None)
                        for i,body in enumerate(item.pages,1)])
    return key


def revisions(path: Path,key: PageKey) -> list[PageRow]:
    file=path.with_name(path.name+".songs.sqlite3")
    writing=isinstance(key,PageWrite)
    if not writing and not file.exists():
        return []
    where=(key.profile,key.project,key.lane)
    with closing(sqlite3.connect(file,timeout=4)) as db,db:
        db.execute("BEGIN IMMEDIATE" if writing else "BEGIN")
        if isinstance(key,PageWrite):
            create_work(db)
            prior=db.execute("SELECT revision,body FROM production_work WHERE profile=? AND project=? AND lane=? AND operation=?",
                             (*where,key.operation)).fetchone()
            if prior:
                if prior!=(key.revision+1,key.payload):
                    raise Conflict()
            else:
                latest=db.execute("SELECT max(revision) FROM production_work WHERE profile=? AND project=? AND lane=?",where).fetchone()[0]
                if (latest or 0)!=key.revision:
                    raise Conflict()
                db.execute("INSERT INTO production_work(profile,project,lane,revision,operation,body) VALUES(?,?,?,?,?,?)",
                           (*where,key.revision+1,key.operation,key.payload))
        elif not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='production_work'").fetchone():
            return []
        return [PageRow(revision=r,saved=s+"Z",payload=b) for r,s,b in db.execute(
            "SELECT revision,saved,body FROM production_work WHERE profile=? AND project=? AND lane=? ORDER BY revision",where)]


class DeepTask(Model):
    topic: int = Field(ge=0,le=5)
    variant: int = Field(ge=0,le=5)
    attempts: list[int] = Field(max_length=7)
    guide: bool
    flat: bool = False
    keyboard: list[int] = Field(default_factory=list, max_length=8)


class DeepResponse(Model):
    context: str
    challenge: str
    tip: str
    prompts: list[str]
    options: list[list[str]]
    examples: list[ListeningExample]
    feedback: list[str]
    correct: bool


def explore(q: DeepTask) -> DeepResponse:
    j=q.variant
    root=[60,67,62,65,69,64][j]
    names="Đô Sol Rê Fa La Mi".split()
    k=names[j]
    if q.topic==0:
        context="Đệm câu hát sáu móc đơn. So ba nhóm đôi trong 3/4 với hai nhóm ba trong 6/8."
        challenge="Đếm từ 1. Chọn các cú mạnh của B rồi thử đặt lại trên lưới."
        options=[["1, 3, 5","1, 4"]]
        prompts=["Điểm nhấn của B"]
        expected=[1-j%2]
        examples=[line(l,[root]*6,g) for l,g in (("A",2+j%2),("B",3-j%2))]
        tip="Nghe cú thứ ba và thứ tư. Chia ba đều khác swing, nơi cú giữa bị dời. So thêm đảo phách ở bài ngắn."
    elif q.topic==1:
        context="Viết bè trên cho hợp âm át. Hai cách viết có thể trùng phím nhưng khác vai trò."
        challenge=f"Từ {k}, đi lên quãng "+("năm giảm." if j%2 else "bốn tăng.")
        prompts=["Khoảng cách","Viết đích"]
        options=[["5 bán âm","6 bán âm","7 bán âm"],[["Fa♯","Sol♭"],["Đô♯","Rê♭"],["Sol♯","La♭"],["Si","Đô♭"],["Rê♯","Mi♭"],["La♯","Si♭"]][j]]
        expected=[1,j%2]
        examples=[line("A",[root,root+5]),line("B",[root,root+6])]
        tip="So nốt cuối. Đếm tên kể cả gốc trước khi thêm dấu. Ở bậc IV nâng, đích thường dẫn lên V."
    elif q.topic==2:
        # Flat side through the sharp side. The pitch classes alone never fix a key.
        pos=[2,3,4,1,5,6][j]
        ring=["Si♭","Fa","Đô","Sol","Rê","La","Mi","Si"]
        relative=["Sol","Rê","La","Mi","Si","Fa♯","Đô♯","Sol♯"]
        signs=["Si♭ Mi♭","Si♭","Không dấu","Fa♯","Fa♯ Đô♯","Fa♯ Đô♯ Sol♯","Fa♯ Đô♯ Sol♯ Rê♯","Fa♯ Đô♯ Sol♯ Rê♯ La♯"]
        direction=-1 if q.flat else 1
        dest=pos+direction
        context="Đổi điểm về cho điệp khúc. Đi từ Đô qua Sol tới Rê, rồi thử chiều giáng qua Fa. Giọng tương đối dùng chung hóa biểu. Cùng chủ giữ nốt gốc."
        if not q.guide:
            context="So hai điểm về. Chọn hóa biểu và hợp âm chung trước khi xem lời giải."
        challenge=f"Từ {k} trưởng, đi một bước về phía "+("thăng." if direction==1 else "giáng.")
        prompts=["Giọng đến","Hóa biểu mới","Thứ tương đối của đích","Thứ cùng chủ với đích","Hợp âm trưởng chung","Kết gợi giọng mới"]
        options=[ring,signs,relative,ring,ring,["A","B"]]
        expected=[dest,dest,dest,dest,pos,j%2]
        other=root+(7 if direction==1 else 5)
        if other>69:
            other-=12
        def cadence(label:str, end:int)->ListeningExample:
            return stack(label,[root,root+4,root+7],[end-5,end-1,end+2],[end,end+4,end+7])
        examples=[cadence(label,other if n==expected[-1] else root) for n,label in enumerate(("A","B"))]
        tip="Cùng một hợp âm có thể thuộc hai giọng. Nghe nốt dẫn ở khối thứ hai đi lên nửa cung về đích. So cú kết, đừng kết luận chỉ từ khối chung."
    elif q.topic==3:
        context="Đệm cùng một gốc. So hợp âm ba, sus, giảm và tăng trong Phòng phím rồi nghe màu nốt bảy."
        challenge=f"Từ {k}maj7 sang {k}7 rồi {k}m7. Giữ gốc và nốt năm."
        prompts=["A → B hạ nốt nào?","B → C hạ nốt nào?","Bass ở C"]
        options=[["Ba","Bảy","Năm"],["Ba","Bảy","Năm"],["Gốc","Nốt ba","Nốt năm"]]
        expected=[1,0,j%3]
        shapes=[[0,4,7,11],[0,4,7,10],[0,3,7,10]]
        examples=[stack(l,sorted(root+x+(12 if l=="C" and i<j%3 else 0) for i,x in enumerate(shape))) for l,shape in zip("ABC",shapes)]
        tip="Tách nốt trên của A và B. Nghe bè dưới ở C, đừng nhầm đổi thế đảo với đổi gốc."
    elif q.topic==4:
        context="Giữ giai điệu khi thử hai cách kết. V về I đảo một có thể nghỉ nhẹ. V về vi với nốt bảy giữ trên cùng có thể kéo dài câu."
        challenge=f"Trong {k} trưởng, tìm bản có bè dưới đi lên một cung từ V. Viết lại hai phương án trong bản đệm."
        prompts=["Cách kết V → vi"]
        options=[["A","B"]]
        expected=[j%2]
        examples=[stack(l,[root-5,root-1,root+2,root+7], [root-3,root,root+4,root+7] if n==j%2 else [root-8,root,root+4,root+7]) for n,l in enumerate("AB")]
        tip="Hát nốt trên rồi lần riêng bass. Nốt đứng yên trên cùng không buộc bè dưới giữ nguyên."
    else:
        context="Tạo câu đáp cho ca sĩ. Giữ khoảng thở cuối vế và nghe nốt đi qua giữa hai nốt trụ."
        challenge="B thay điều gì ở tiếng cuối? Viết lại hai ô, giữ một nét nhận ra được."
        prompts=["Khác biệt của B"]
        options=[["Đổi điểm kết","Dời thời điểm"]]
        expected=[j%2]
        examples=[line(l,[root,root+2,root+4,root+(2 if l=="A" or j%2 else 0)]) for l in "AB"]
        for s in examples:
            s.notes[-1].length=100
        if j%2:
            examples[1].notes[-1].tick+=120
        tip="Gõ nhịp rồi hát riêng đích. Nốt lướt ngoài hợp âm có thể dẫn tới điểm nhấn, hãy nghe trước khi xóa."
    feedback=[]
    for i,target in enumerate(expected):
        ok=i<len(q.attempts) and (q.attempts[i]==target or
            (q.topic==2 and i==4 and q.attempts[i]==dest))
        if q.guide or q.attempts:
            feedback.append(prompts[i]+" · "+("đúng" if ok else
                ("thử "+options[i][target] if q.guide else "kiểm lại")))
    if q.topic==2 and q.keyboard:
        aim=[60+(other%12)+gap for gap in (0,2,4,5,7,9,11,12)]
        mismatch=next((i+1 for i,n in enumerate(aim) if q.keyboard[i:i+1]!=[n]),None)
        feedback.append(f"Phím {mismatch} · nghe lại hai nốt quanh bước này" if mismatch else "Tám phím · đúng")
    return DeepResponse(context=context,challenge=challenge,tip=tip,prompts=prompts,options=options,examples=examples,
                        feedback=feedback,correct=bool(feedback) and all(x.endswith("· đúng") for x in feedback))


class TrialReview(Model):
    skill: str
    distinct: int
    due: int
    round: int


def trial_reviews(rows: list[PageRow], policy: Policy = Policy()) -> list[TrialReview]:
    """Self-practice reminders only. Derive them from saved pages, never award mastery."""
    result = []
    pages = [(row, json.loads(row.payload)) for row in rows]
    daw = any(page.get("kind") in ("out", "web", "return") and "plan" in page for _, page in pages)
    skills = [str(i) for i in range(1, 7)] if daw else ["line", "form", "mix"]
    for skill in skills:
        seen: set[str] = set()
        due = level = 0
        for row, page in pages:
            text = page.get("text")
            if daw:
                plan = page.get("plan")
                if not isinstance(plan, dict) or page.get("kind") not in ("web", "return"):
                    continue
                if page.get("drill") or page.get("job") or page.get("decision") in ("Thử lại","Tôi muốn thử lại","Chưa xác định"):
                    continue
                text = dict(selfTrial=str(plan.get("lesson")), trialHelp="yes" if plan.get("help") or plan.get("mode") == "Có hướng dẫn" else "no",
                            material=plan.get("source"), reflection=page.get("reason"))
            if not isinstance(text,dict) or text.get("selfTrial") != skill or text.get("trialHelp") != "no":
                continue
            key = text.get("material")
            if not isinstance(key,str) or not key or key in seen or not text.get("reflection"):
                continue
            if skill == "mix" and not page.get("check"):
                continue
            at = int(datetime.fromisoformat(row.saved.replace("Z","+00:00")).timestamp())
            seen.add(key)
            if due and at >= due:
                level += 1
                due = at + policy.later if level == 2 else 0
            elif not level and len(seen) >= policy.distinct:
                due, level = at + policy.first, 1
        result.append(TrialReview(skill=skill,distinct=len(seen),due=due,round=level))
    return result


def production_router(path: Path) -> APIRouter:
    router=APIRouter(prefix="/production")
    @router.post("/read")
    def read(item:PageKey)->list[PageRow]:
        return revisions(path,item)

    @router.post("/trials")
    def reviews(item: PageKey) -> list[TrialReview]:
        return trial_reviews(revisions(path,item))

    @router.put("/save")
    def save(item:PageWrite)->list[PageRow]:
        return revisions(path,item)

    @router.post("/validate")
    def validate(item: PageTransfer) -> bool:
        if item.lane.startswith(("theory","daw-")) or len(item.saved)>len(item.pages):
            raise Conflict()
        return True

    @router.put("/import")
    def transfer(item: PageTransfer) -> PageKey:
        return import_work(path, item)

    router.post("/explore")(explore)
    router.get("/lessons")(production_lessons)
    return router


class StudioLesson(Model):
    title: str
    unit: str
    listen: str
    experiment: str
    daw: str
    independent: str
    repair: str


def production_lessons() -> list[StudioLesson]:
    rows=[
      ("Yêu cầu","P01.01","Đoạn đầu có khoảng trống cho lời? Điệp khúc vào ở đâu?",
       "Đặt hai mốc, nghe đầu đoạn và điểm vào. So bản ít lớp với đủ lớp.",
       "Playlist → thêm time marker ở đầu hai câu. Đo chiều dài ở chế độ SONG. P06 và P07 giúp chọn phần demo.",
       "Viết vai trò từng lớp và điều còn phải hỏi ca sĩ. Giữ một tiêu chí nghe cho mỗi mốc.",
       "Nếu chưa có giọng, dùng giai điệu dẫn. Chưa thể kết luận lời có bị lấn hay không."),
      ("Nhịp","P02.01","Cú vỗ đẩy câu tới hay làm mất phách?",
       "Tách hi-hat. So thẳng với swing rồi giữ vị trí, đổi lực ở ô 8.",
       "Channel Rack → đặt kick và clap. Trong Piano Roll dùng Alt khi kéo lệch lưới, đổi Velocity riêng.",
       "Viết vòng tám ô có một điểm nhấn, một khoảng nghỉ và tín hiệu báo chuyển.",
       "Kiểm ô 8 bước 16 sang bước 1. Nếu nghe đúp, bỏ cú sát mép rồi gõ đều qua chỗ nghỉ."),
      ("Bass","P03.01","Đuôi nốt còn ngân khi kick kế tiếp vào không?",
       "Nghe riêng từng lớp rồi ghép. Rút trường độ mà giữ nguyên phím. So lại ở tai nghe nhỏ.",
       "Piano Roll → kéo cạnh phải nốt bass. Solo rồi mở lại kick. Chỉ thử ducking nếu nghe thấy vấn đề.",
       "Giữ hai đường bass tám ô. Chọn điểm cần rõ nhịp và thử lại ở nửa sau.",
       "Trùng thời gian là dữ kiện. So ngắn và dài ở cùng âm vực trước khi nhận xét che lấp."),
      ("Viết câu","P04.01","Hát lại mô-típ hai ô. Chỗ nào nên để người hát lấy hơi?",
       "Giữ hướng đi, đổi vị trí nốt. So hai nền với cùng giai điệu và nghe riêng câu đáp.",
       "Piano Roll → chép mẫu sang pattern mới. Dùng Ghost channels khi so bè nền và nốt lướt.",
       "Viết hai cách phát triển 16 ô. Nêu nét nhận diện và khoảng để lời vào.",
       "Một nốt ngoài hợp âm có thể dẫn tới nốt trụ. So đích sau nó trước khi sửa."),
      ("Âm sắc","P05.01","Đầu tiếng có tới đúng lúc? Đuôi có lấn nốt sau?",
       "Giữ A. Đổi một tham số. Attack là thời gian vào, decay là lúc hạ tới mức sustain, release là đuôi sau nhả.",
       "Thử sóng trong 3x Osc. Đối chiếu bao âm lượng trong Channel settings và dùng Fruity Filter để nghe lọc.",
       "Lưu hai thiết lập cho cùng câu, chọn vai trò và kiểm ở cả hai mốc.",
       "Nếu nghe chậm dù MIDI đúng, giảm attack. Nếu nốt chồng, thử giảm release trước khi cắt nốt."),
      ("Bố cục","I08.01","Người nghe có nhận ra lúc sang phần mới khi giữ nguyên âm lượng?",
       "Thử thêm lớp ở đích rồi bớt lớp ngay trước đích. Nghe từ một ô trước mốc.",
       "Playlist → xếp pattern theo mốc, chọn vùng demo rồi xuất Full song khi xong bản dài.",
       "Lưu demo 60–90 giây. Tạo bản dài có mở, phát triển, khoảng nghỉ và điểm dừng.",
       "Nghe hai lần lặp sát nhau. Nếu định giữ nguyên, ghi yếu tố khác dẫn người nghe đi tiếp."),
      ("Mix","I05.01","Câu cuối rõ hơn có làm hẹp điệp khúc?",
       "Đặt fader trước. Thử pan rồi mono. Chỉ dùng EQ, nén hay vang khi đã nêu điều cần nghe.",
       "Mixer → giảm kênh lấn. Thử Parametric EQ 2, Fruity Limiter hoặc Reeverb 2 trên send, so bypass cùng mức.",
       "Đoán trước, sửa một biến ở mốc 1. So cả hai mốc và ghi tác dụng phụ.",
       "Nếu mono mất nét, nghe từng lớp. Với stereo chỉ nhận xét tổng, quay lại phiên gốc để sửa kênh."),
      ("Kiểm bản giao","A07.01","Cân mức rồi so đoạn thưa và đoạn dày. Đầu tiếng còn rõ không?",
       "Mix chỉnh quan hệ từng lớp. Master chỉnh tổng và định dạng. Giữ A trước khi thêm bão hòa. Nếu chỉ to hơn, thử trở lại A.",
       "Xuất WAV từ cùng điểm đầu Playlist. Chọn Full song, kiểm đuôi. Với stems, chọn Split mixer tracks và đặt tên theo yêu cầu.",
       "Đọc lại bản xuất, nghe điểm đầu và cuối. Nêu một xử lý bạn quyết định bỏ.",
       "Hai kênh giống hệt chưa chứng minh có không gian stereo. Kiểm pan ở mix. Khoảng im có thể chủ ý."),
      ("Tình huống","A08.01","Điểm nào phải rõ hơn sau phản hồi? Chỗ nào cần giữ nguyên?",
       "Lưu phương án đầu, giữ A, thay một chi tiết ở nháp. Luân phiên A/B tại hai mốc trước khi chốt.",
       "Tạo bản mới với Save as. Đặt time marker trên Playlist tại hai mốc. Xuất cùng vùng và cùng định dạng.",
       "Giải quyết một yêu cầu bằng hai cách, thử lại trên đoạn chưa dùng.",
       "Nếu chỉ khác mức nghe, thử bớt một lớp ngay trước mốc. Kiểm lại cả phần cần giữ."),
      ("Tốt nghiệp","R03.01","Điều gì trong bản đã chốt trả lời yêu cầu của người nghe?",
       "Tạo A từ yêu cầu, B sau phản hồi, thử C rồi nghe lại cả ba. Chọn bản có lý do rõ nhất.",
       "Lưu file dự án riêng từng lần sửa. Mở WAV trong Playlist trống, kiểm mốc, đầu và đuôi trước khi giao.",
       "Tự bảo vệ một quyết định bằng hai mốc, kiểm thư mục giao và ghi điều cần thử ở dự án sau.",
       "Nếu không nghe được thay đổi, quay lại Mix. Kiểm bản đã chọn trước khi xuất, không gửi sổ riêng."),
    ]
    return [StudioLesson(title=t,unit=u,listen=l,experiment=x,daw=f,independent=i,repair=r)
            for t,u,l,x,f,i,r in rows]

