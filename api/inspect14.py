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
        if b or (any(x is not None for x in (channel,pitch,bass)) and
                 (channel is None or pitch is None or bass is None or channel==bass)):
            raise ValueError("Đọc từng MIDI. Cần đủ số nốt kick và hai kênh riêng hoặc để trống cả ba.")
        kick = (channel,pitch) if channel and pitch is not None else None
        return {"midi":timeline(a,kick,bass,hook),"source":revision(a)}
    if b:
        reports, pair = inspect_pair(a,b,expected,aligned)
    else:
        reports, pair = [read_wave(a,ext)], None
    rows = [describe(r) for r in reports]
    return dict(rows=rows,pair=pair,source=revision(a),clips=previews(reports,0,rows[0]["length"],False))


@router.post("/inspect14")
async def inspect_local(request: Request, size: int, ext: Literal["wav","mid","midi"],
                        expected: str = "", aligned: bool = False,
                        channel: int | None = Query(None,ge=1,le=16),
                        pitch: int | None = Query(None,ge=0,le=127),
                        bass: int | None = Query(None,ge=1,le=16),
                        hook: int | None = Query(None,ge=1,le=65536)) -> dict[str, Any]:
    if ext!="wav" and int(request.headers["content-length"])>524288:
        raise HTTPException(413,"Chọn MIDI tối đa 512 KiB.")
    try:
        return await run_in_threadpool(inspect,await request.body(),size,ext,expected,aligned,channel,pitch,bass,hook)
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from exc
