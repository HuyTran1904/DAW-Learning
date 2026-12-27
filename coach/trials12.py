"""Backend-only live test policy. Never accept ledger paths, case flags or proof from HTTP."""
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import httpx

from .budget11 import Budget, HOLD, MODEL, NANO, MAX_INPUT, MAX_OUTPUT
from .gemini11 import URL, Context

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / ".local-grading/v2/preview.sqlite3"
ORDER = ("L3","L2","L1")


def permission() -> str:
    if os.getenv("CI") or os.getenv("PYTEST_CURRENT_TEST"):
        return "disabled"
    if os.getenv("DAW_GEMINI_LIVE")!="1":
        return "flag"
    if not os.getenv("GEMINI_API_KEY","").strip():
        return "missing_key"
    if os.getenv("DAW_LIBRARY") and Path(os.environ["DAW_LIBRARY"]).resolve()!=LIBRARY.resolve():
        return "library"
    ledger=Budget(LIBRARY)
    if not ledger.file.is_file():
        return "consent"
    status=ledger.status()
    if status["provider"]!="gemini" or not status["epoch"]:
        return "consent"
    if status["available"]<HOLD/NANO or not ledger.trials()["remaining"]:
        return "budget"
    return ""


async def metadata() -> bool:
    return not permission() and await model_available()


async def model_available() -> bool:
    try:
        key=os.environ["GEMINI_API_KEY"].strip()
        async with httpx.AsyncClient(trust_env=False,timeout=8,follow_redirects=False) as client:
            r=await client.get(URL,headers={"x-goog-api-key":key})
            if r.status_code!=200:
                return False
            data=r.json()
            return (data["name"]=="models/"+MODEL and "generateContent" in data["supportedGenerationMethods"]
                    and data["inputTokenLimit"]>=MAX_INPUT and data["outputTokenLimit"]>=MAX_OUTPUT)
    except (httpx.HTTPError,ValueError,TypeError,LookupError):
        return False


@dataclass
class Trial:
    case: str
    epoch: str
    expected: str
    transport: httpx.MockTransport | None = None
    digest: str = ""
    result: dict | None = None
    check: str = ""
    identifier: str = ""

    def options(self, context: Context, epoch: str) -> dict:
        if self.digest or epoch!=self.epoch:
            raise ValueError("stale")
        self.digest=hashlib.sha256(context.model_dump_json().encode()).hexdigest()
        if self.transport is None and (not self.expected or self.expected!=self.digest or permission()):
            raise ValueError("preflight")
        return dict(case=self.case,auto=True,transport=self.transport)
