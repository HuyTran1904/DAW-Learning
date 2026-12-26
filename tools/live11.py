"""Manual, explicit, metered smoke. Never run by the default suite."""
import asyncio
import os
from pathlib import Path
from uuid import uuid4

import httpx

from coach.gemini11 import Action, Context, URL, generate
from coach.budget11 import HOLD, NANO, MODEL


async def main() -> int:
    print(MODEL, "· kiểm danh mục và gửi Check connection · dự phòng USD", HOLD/NANO, flush=True)
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key or os.getenv("DAW_GEMINI_LIVE") != "1" or os.getenv("CI") or os.getenv("PYTEST_CURRENT_TEST"):
        print("Chưa bật kiểm tra thật.")
        return 2
    try:
        async with httpx.AsyncClient(trust_env=False, timeout=8) as client:
            r = await client.get(URL, headers={"x-goog-api-key": key})
            if r.status_code != 200 or "generateContent" not in r.json()["supportedGenerationMethods"]:
                print("Không xác minh được model", r.status_code)
                return 2
    except (httpx.HTTPError, ValueError, LookupError, TypeError):
        return 2
    db = Path(os.getenv("DAW_LIBRARY", ".local-grading/v2/preview.sqlite3")).resolve()
    audit, answer = await generate(db, Action(id=str(uuid4()),epoch="0"*32),
                                   Context(question="Check connection"), auto=True)
    print(audit.model_dump_json())
    return 0 if answer and audit.status == "applied" else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
