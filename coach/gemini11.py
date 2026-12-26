"""Single outbound boundary. No files, tools, URLs from the client or raw response logging."""
import asyncio
import json
import os
import re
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
    level: Literal["new", "basic", "deep"] = "new"
    goal: str = Field(default="", max_length=240)
    facts: list[str] = Field(default_factory=list, max_length=10)
    constraints: list[str] = Field(default_factory=list, max_length=6)
    revision: str = Field(default="", max_length=64)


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


class Probe(Strict):
    connection: Literal["ready"]


def payload(context: Context, instruction: str, response: type[Strict], key: str) -> dict:
    text = context.model_dump_json()
    plain = " ".join([context.question, context.goal, context.revision, *context.facts, *context.constraints])
    if PRIVATE.search(plain) or key in text or any(PRIVATE.search(s) for s in (context.question,context.goal)):
        raise ValueError("privacy")
    body = {"systemInstruction": {"parts": [{"text": instruction}]},
            "contents": [{"role": "user", "parts": [{"text": text}]}],
            "generationConfig": {"responseMimeType": "application/json",
                                 "responseJsonSchema": response.model_json_schema(),
                                 "thinkingConfig": {"thinkingLevel": "minimal"},
                                 "maxOutputTokens": MAX_OUTPUT if response != Probe else 128}}
    # Conservative byte envelope for text, including schema and instructions.
    if len(json.dumps(body, ensure_ascii=False).encode()) + 512 > MAX_INPUT:
        raise ValueError("context")
    return body


def reconcile(data: dict, ledger: Budget, audit: Audit) -> None:
    usage = data.get("usageMetadata", {})
    counts = [usage.get(k, 0) for k in ("promptTokenCount", "candidatesTokenCount", "thoughtsTokenCount")]
    if not all(type(n) is int and 0 <= n <= 10**7 for n in counts) or not counts[0]:
        return
    if usage.get("totalTokenCount") != sum(counts):
        return
    audit.input_tokens, audit.output_tokens, audit.thoughts = counts
    audit.usd = ledger.settle(audit.request_id, *counts)
    audit.held = False


async def generate(library: Path, action: Action, context: Context, *,
                   instruction: str = "Return connection ready in the specified JSON format.",
                   response: type[Strict] = Probe,
                   validate: Callable[[Strict], None] | None = None,
                   disconnected: Callable[[], Awaitable[bool]] | None = None,
                   transport: httpx.AsyncBaseTransport | None = None,
                   auto: bool = False) -> tuple[Audit, Strict | None]:
    started = time.monotonic()
    audit = Audit(request_id=action.id, revision=context.revision)
    ledger = Budget(library)
    key = os.getenv("GEMINI_API_KEY", "").strip()
    def reject(reason: str) -> tuple[Audit, None]:
        audit.reason = reason
        return audit, None

    if not key:
        return reject("missing_key")
    if transport is None and (os.getenv("CI") or os.getenv("PYTEST_CURRENT_TEST")
                              or auto and os.getenv("DAW_GEMINI_LIVE") != "1"):
        return reject("disabled")
    if not SLOT.acquire(False):
        return reject("busy")
    try:
        try:
            body = payload(context, instruction, response, key)
        except ValueError:
            return reject("privacy")
        if disconnected and await disconnected():
            return reject("cancelled")
        if reason := ledger.reserve(audit.request_id, action.epoch, auto):
            return reject(reason)
        audit.calls, audit.held, audit.usd = 1, True, HOLD/NANO
        audit.provider = "mock" if transport is not None else "gemini"
        async with httpx.AsyncClient(transport=transport, trust_env=False, follow_redirects=False,
                                     timeout=httpx.Timeout(22, connect=5)) as client:
            async with asyncio.timeout(27):
                async with client.stream("POST", URL+":generateContent", json=body,
                                         headers={"x-goog-api-key": key}) as result:
                    if result.status_code != 200:
                        return reject(f"http_{result.status_code}")
                    raw = bytearray()
                    async for chunk in result.aiter_bytes():
                        raw.extend(chunk)
                        if len(raw) > 65536:
                            return reject("oversize")
        data = json.loads(raw)
        reconcile(data, ledger, audit)
        if disconnected and await disconnected():
            return reject("cancelled")
        if not auto and ledger.status()["epoch"] != action.epoch:
            return reject("stale")
        model = data.get("modelVersion", "")
        if model and not re.fullmatch(MODEL+r"(?:-[0-9.]+)?", model):
            return reject("model")
        audit.received = model
        candidate, = data["candidates"]
        if candidate["finishReason"] != "STOP":
            return reject("incomplete")
        content = "".join(p["text"] for p in candidate["content"]["parts"] if not p.get("thought"))
        if key in content or audit.held:
            return reject("unverified")
        parsed = response.model_validate_json(content)
        if validate:
            validate(parsed)
        audit.applied = [k for k, v in parsed.model_dump().items() if v]
        audit.status = "simulated" if transport is not None else "applied"
        return audit, parsed
    except (TimeoutError, httpx.TimeoutException):
        return reject("timeout")
    except httpx.HTTPError:
        return reject("network")
    except (ValueError, LookupError, TypeError, AttributeError, OverflowError, RecursionError):
        return reject("invalid")
    finally:
        SLOT.release()
        audit.elapsed_ms = round(1000*(time.monotonic()-started))
