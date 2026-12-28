"""A/B and notation inspections never enter provider context."""
from typing import Any, Literal

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.concurrency import run_in_threadpool

from coach.inspection14 import describe, inspect_pair, read_wave, revision, timeline
from .mix_coach import previews

router = APIRouter()


def inspect(raw: bytes, size: int, ext: str, expected: str, aligned: bool,
            channel: int | None, pitch: int | None, bass: int | None, hook: int | None) -> dict[str, Any]:
    a, b = raw[:size], raw[size:]
    if not 0 < size <= len(raw) or max(len(a),len(b))>32*1024**2:
        raise ValueError("Mỗi bản cần có dữ liệu, tối đa 32 MiB.")
    if ext in {"mid","midi"}:
        if max(len(a),len(b))>524288 or (any(x is not None for x in (channel,pitch,bass)) and
                 (channel is None or pitch is None or bass is None or channel==bass)):
            raise ValueError("Đọc từng MIDI. Cần đủ số nốt kick và hai kênh riêng hoặc để trống cả ba.")
        kick = (channel,pitch) if channel and pitch is not None else None
        result={"midi":timeline(a,kick,bass,hook),"source":revision(a)}
        if b:
            from coach.focus15 import compare_midi
            if not aligned or expected!=revision(a) or a==b:
                raise ValueError("Cần đúng phiên bản A và bản B khác cùng đoạn.")
            other=timeline(b,kick,bass,hook)
            result.update(midi_b=other,positions=compare_midi(result["midi"],other),revision_b=revision(b))
        return result
    if b:
        reports, pair = inspect_pair(a,b,expected,aligned)
    else:
        reports, pair = [read_wave(a,ext)], None
    rows = [describe(r) for r in reports]
    return dict(rows=rows,pair=pair,source=revision(a),clips=previews(reports,0,rows[0]["length"],False))


@router.post("/inspect14")
async def inspect_local(request: Request, size: int, ext: Literal["wav","mid","midi"],
                        style: Literal["","Trap","Trap Soul","R&B","Neo-Soul","Pop R&B","Pop","V-Pop","Ballad","Mix"]="",
                        role: Literal["unknown","stem","mix"]="unknown",
                        goal: Literal["auto","timing","space","groove","mono","hook"]="auto",
                        exercise: Literal["","free","dynamics"]="",
                        mapping: Literal["","gm10"]="",
                        expected: str = "", aligned: bool = False,
                        channel: int | None = Query(None,ge=1,le=16),
                        pitch: int | None = Query(None,ge=0,le=127),
                        bass: int | None = Query(None,ge=1,le=16),
                        hook: int | None = Query(None,ge=1,le=65536)) -> dict[str, Any]:
    if ext!="wav" and (size>524288 or int(request.headers["content-length"])-size>524288):
        raise HTTPException(413,"Chọn MIDI tối đa 512 KiB.")
    try:
        from coach.focus15 import focus, drum_check, dynamics_card
        dynamics=exercise=="dynamics"
        if dynamics and (ext=="wav" or style!="Trap" or goal!="groove" or mapping!="gm10"
                         or any(v is not None for v in (channel,pitch,bass,hook))):
            raise ValueError("Xác nhận ánh xạ bài Trap kênh 10 hoặc chọn tập bằng tay.")
        if mapping and not dynamics:
            raise ValueError("Ánh xạ chỉ dùng trong bài lực đánh.")
        result=await run_in_threadpool(inspect,await request.body(),size,ext,expected,aligned,channel,pitch,bass,hook)
        # Older clients use groove for both timing and the exercise. Supply
        # numeric comparisons only, never infer a mapping from the file.
        legacy=(not exercise and style=="Trap" and goal=="groove" and "midi_b" in result
                and {36,38,42}.issubset(n["pitch"] for n in result["midi"]["notes"] if n["channel"]==10))
        if (dynamics or legacy) and "midi_b" in result:
            result["drums"]=drum_check(result["midi"],result["midi_b"],confirmed=dynamics)
        level=dynamics or legacy
        card=dynamics_card(result,dynamics) if level else focus(result,style,role,goal)
        result["card"]=card
        if request.headers.get("x-teacher15")=="preview":
            from .teacher15 import register,Pending,teacher
            from time import monotonic
            from hashlib import sha256
            right=result.get("revision_b") or (result.get("pair") or {}).get("revision","")
            rev=sha256((result["source"]+right+style+role+goal+str((channel,pitch,bass,hook,exercise,mapping,result.get("drums")))).encode()).hexdigest()[:20]
            basis=("midi" if "midi" in result else "single" if not result.get("pair") else
                   "gain" if result["pair"].get("same_shape") else "uncertain" if result["pair"].get("uncertain") else "pair")
            if level:
                basis="dynamics" if dynamics else "unmapped"
            packet=teacher.Packet("MIDI" if "midi" in result else "WAV",("M0","M1"),(card["action"],),
                    (card["measured"],card["method"]),"new",style,goal,rev,(role,card["limit"]),basis=basis)
            result["teacher15"]=register(request,Pending(packet,"",(),monotonic()+600))
        return result
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from exc
