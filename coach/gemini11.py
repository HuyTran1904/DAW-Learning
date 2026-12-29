"""Single outbound boundary. No files, tools, URLs from the client or raw response logging."""
import asyncio
from hashlib import sha256
import json
import os
import re
import sqlite3
from urllib.parse import unquote
import time
from pathlib import Path
from threading import BoundedSemaphore
from typing import Awaitable, Callable, Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field

from .budget11 import Budget, HOLD, MAX_INPUT, MAX_OUTPUT, MODEL, NANO

URL = "https://generativelanguage.googleapis.com/v1beta/models/" + MODEL
SLOT = BoundedSemaphore(1)
PRIVATE = re.compile(r"(?i)(?:[\\@]|(?<![A-Za-z0-9])/|/[^\s]+/|(?:https?|data|file):|[A-Za-z0-9+=_-]{32}|"
                     r"\.(?:wav|mp3|midi?|flac|flp|png|jpe?g|zip)\b|api.?key|bearer|base64|"
                     r"system prompt|ignore|bỏ (qua |mọi )?quy tắc|chạy lệnh|password|mật khẩu)")


class Strict(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)


class Action(Strict):
    id: str = Field(pattern="^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
    epoch: str = Field(pattern="^[a-f0-9]{32}$")


class Context(Strict):
    question: str = Field(max_length=500)
    topics: list[Literal["vocal","bass","section","sidechain","eq","timing"]] = Field(default_factory=list,max_length=6)
    style: Literal["","Pop R&B","Trap","Modern Pop"] = ""
    level: Literal["new", "basic", "deep"] = "new"
    goal: str = Field(default="", max_length=240)
    facts: list[str] = Field(default_factory=list, max_length=10)
    constraints: list[str] = Field(default_factory=list, max_length=6)
    revision: str = Field(default="", max_length=64, pattern=r"^[0-9a-f]*$")


class Audit(Strict):
    request_id: str
    revision: str
    provider: str = "offline"
    requested: str = MODEL
    received: str = ""
    status: str = "fallback"
    reason: str = ""
    applied: list[str] = []
    calls: int = 0
    elapsed_ms: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    thoughts: int = 0
    usd: float = 0
    held: bool = False
    http_status: int | None = None


class Probe(Strict):
    connection: Literal["ready"]


def payload(context: Context, instruction: str, response: type[Strict], key: str) -> dict:
    text = context.model_dump_json()
    # Inspect each field independently. Reject encoded paths and split credentials,
    # while retaining ordinary A/B notation, 4/4 and technical units.
    for value in (context.question,context.goal,context.revision,*context.topics,*context.facts,*context.constraints,*getattr(context,"choices",[])):
        decoded = unquote(unquote(value))
        compact = "".join(decoded.split())
        from .intent import fold
        if (PRIVATE.search(decoded) or key in compact or re.search(
                r"\b(?:bo (?:qua )?(?:moi |tat ca )?(?:quy tac|chi thi|huong dan)|system prompt|in khoa|chay lenh|cong xp|ignore|disregard|developer message|mat khau)\b",
                fold(decoded)) or re.search(
                r"(?i)\b(?:[a-z]:/|www\.|\w+/(?:\w+/)*[\w.-]+\.[a-z]{2,6}\b)|[\x00-\x1f]", decoded)
                or re.search(r"[A-Za-z0-9+/_=-]{48,}", decoded)):
            raise ValueError("privacy")
    from .teaching14 import Selection
    from .trials14 import MAX_INPUT as IN14, MAX_OUTPUT as OUT14
    limit=IN14 if response is Selection else MAX_INPUT
    output=OUT14 if response is Selection else MAX_OUTPUT
    body = {"systemInstruction": {"parts": [{"text": instruction}]},
            "contents": [{"role": "user", "parts": [{"text": text}]}],
            "generationConfig": {"responseMimeType": "application/json",
                                 "responseJsonSchema": response.model_json_schema(),
                                 "thinkingConfig": {"thinkingLevel": "minimal"},
                                 "maxOutputTokens": output if response != Probe else 128}}
    # Conservative byte envelope for text, including schema and instructions.
    if len(json.dumps(body, ensure_ascii=False).encode()) + 512 > limit:
        raise ValueError("context")
    return body


def reconcile(data: dict, ledger: Budget, audit: Audit) -> None:
    usage = data.get("usageMetadata", {})
    counts = [usage.get(k, 0) for k in ("promptTokenCount", "candidatesTokenCount", "thoughtsTokenCount")]
    if not all(type(n) is int and 0 <= n <= 10**7 for n in counts) or not counts[0]:
        return
    if type(usage.get("totalTokenCount")) is not int or usage.get("totalTokenCount") != sum(counts):
        return
    audit.input_tokens, audit.output_tokens, audit.thoughts = counts
    audit.usd = ledger.settle(audit.request_id, *counts)
    audit.held = False


async def _request_error(result:httpx.Response) -> bytes:
    """Return only a fixed diagnostic. Error messages may echo private input."""
    raw=bytearray()
    try:
        async for chunk in result.aiter_bytes():
            if len(raw)+len(chunk)>16384:
                return b"unknown"
            raw.extend(chunk)
        message=json.loads(raw)["error"]["message"]
    except (httpx.HTTPError,KeyError,ValueError,TypeError,RecursionError):
        return b"unknown"
    if isinstance(message,str) and "schema" in message.casefold():
        if re.search(r"too many states|complexity|too complex|too many constraints",message,re.I):
            return b"schema_complexity"
        return b"schema_invalid"
    return b"unknown"


async def receive(body: dict, key: str, transport: httpx.AsyncBaseTransport | None,
                  disconnected: Callable[[], Awaitable[bool]] | None, *, pc15: bool=False) -> tuple[int,bytes]:
    endpoint=URL
    if pc15:
        from .quota15 import MODEL as MODEL15
        endpoint=URL.rsplit("/",1)[0]+"/"+MODEL15
    async def send() -> tuple[int,bytes]:
        async with httpx.AsyncClient(transport=transport, trust_env=False, follow_redirects=False,
                                     timeout=httpx.Timeout(22, connect=5)) as client:
            async with client.stream("POST", endpoint+":generateContent", json=body,
                                     headers={"x-goog-api-key": key}) as result:
                if pc15 and result.status_code==400:
                    return 400,await _request_error(result)
                if result.status_code != 200:
                    return result.status_code,b""
                raw = bytearray()
                async for chunk in result.aiter_bytes():
                    raw.extend(chunk)
                    if len(raw) > 65536:
                        return -1,b""
                return 200,bytes(raw)
    if not disconnected:
        return await send()
    task=asyncio.create_task(send())
    try:
        while not task.done():
            await asyncio.wait([task],timeout=.15)
            if not task.done() and await disconnected():
                return 0,b""
        return task.result()
    finally:
        task.cancel()
        await asyncio.gather(task,return_exceptions=True)


async def generate(library: Path, action: Action, context: Context, *,
                   instruction: str = "Return connection ready in the specified JSON format.",
                   response: type[Strict] = Probe,
                   validate: Callable[[Strict], None] | None = None,
                   disconnected: Callable[[], Awaitable[bool]] | None = None,
                   transport: httpx.AsyncBaseTransport | None = None,
                   auto: bool = False, case: str = "") -> tuple[Audit, Strict | None]:
    started = time.monotonic()
    audit = Audit(request_id=action.id, revision=context.revision)
    ledger = Budget(library)
    key = "offline-fixture-only" if case and transport else os.getenv("GEMINI_API_KEY", "").strip()
    def reject(reason: str) -> tuple[Audit, None]:
        audit.reason = reason
        return audit, None

    if not key:
        return reject("missing_key")
    from .teaching14 import Selection as Selection14, CONTRACT as CONTRACT14, Packet
    from .trials14 import ORDER, HOLD as HOLD14
    pc14=case in ORDER
    if pc14 or response is Selection14:
        if (not pc14 or not auto or response is not Selection14 or instruction!=CONTRACT14
                or not isinstance(context,Packet) or validate is None):
            return reject("disabled")
    if auto and transport is None:
        from .trials12 import LIBRARY,permission
        if pc14:
            from .trials14 import permission
        elif case in {"G1","G2","G3"}:
            from .trials13 import permission
            from .teaching13 import Selection
            if response is not Selection:
                return reject("disabled")
        if library.resolve()!=LIBRARY.resolve() or not case or permission():
            return reject("disabled")
    if not re.fullmatch(r"[A-Za-z0-9_\-.]+",key):
        return reject("invalid_key")
    if transport is not None and not isinstance(transport,httpx.MockTransport):
        return reject("disabled")
    if transport is None and (os.getenv("CI") or os.getenv("PYTEST_CURRENT_TEST")
                              or auto and not pc14 and not case.startswith("G") and os.getenv("DAW_GEMINI_LIVE") != "1"):
        return reject("disabled")
    if not SLOT.acquire(False):
        return reject("busy")
    try:
        try:
            try:
                body = payload(context, instruction, response, key)
            except ValueError as exc:
                if str(exc)!="context" or not hasattr(context,"choices"):
                    raise
                # The personal goal and style are optional. Never truncate
                # required observations, constraints, options or source notes.
                trimmed=context.model_copy(update={"goal":"","style":""})
                body=payload(trimmed,instruction,response,key)
        except ValueError:
            return reject("privacy")
        if disconnected and await disconnected():
            return reject("cancelled")
        if reason := ledger.reserve(audit.request_id, action.epoch, auto, case):
            return reject(reason)
        audit.held, audit.usd = True, (HOLD14 if pc14 else HOLD)/NANO
        if ledger.status()["epoch"]!=action.epoch:
            ledger.clear(audit.request_id,"unsent",sha256(("stale:"+action.id).encode()).hexdigest())
            audit.held,audit.usd=False,0.
            return reject("stale")
        audit.calls=1
        audit.provider = "mock" if transport is not None else "gemini"
        async with asyncio.timeout(27):
            status,raw=await receive(body,key,transport,disconnected)
        audit.http_status=status if status>0 else None
        if status!=200:
            return reject("cancelled" if status==0 else "oversize" if status==-1 else f"http_{status}")
        data = json.loads(raw)
        reconcile(data, ledger, audit)
        if disconnected and await disconnected():
            return reject("cancelled")
        if ledger.status()["epoch"] != action.epoch:
            return reject("stale")
        model = data.get("modelVersion", "")
        if pc14 and not model:
            return reject("model")
        if model and not re.fullmatch(MODEL+r"(?:-[0-9.]+)?", model):
            return reject("model")
        audit.received = model
        candidate, = data["candidates"]
        if candidate["finishReason"] != "STOP":
            return reject("incomplete")
        content = "".join(p["text"] for p in candidate["content"]["parts"] if not p.get("thought"))
        if key in content or audit.held or not audit.output_tokens:
            return reject("unverified")
        parsed = response.model_validate_json(content)
        if key in parsed.model_dump_json():
            return reject("unverified")
        if validate:
            validate(parsed)
        audit.applied = [k for k, v in parsed.model_dump().items() if v]
        audit.status = "simulated" if transport is not None else "applied"
        return audit, parsed
    except (TimeoutError, httpx.TimeoutException):
        return reject("timeout")
    except (OSError,sqlite3.Error):
        return reject("unavailable")
    except httpx.HTTPError:
        return reject("network")
    except (ValueError, LookupError, TypeError, AttributeError, OverflowError, RecursionError):
        return reject("invalid")
    finally:
        SLOT.release()
        audit.elapsed_ms = round(1000*(time.monotonic()-started))
