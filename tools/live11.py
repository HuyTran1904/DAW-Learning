"""Manual, explicit, metered smoke. Never run by the default suite."""
import argparse
import asyncio
import os
from pathlib import Path
from uuid import uuid4

import httpx

from coach.gemini11 import Action, Context, URL, generate
from coach.budget11 import HOLD, NANO, MODEL


async def main(lesson: bool = False) -> int:
    question = "EQ là gì?" if lesson else "Check connection"
    print(MODEL, "· kiểm danh mục rồi gửi", question, "· dự phòng USD", HOLD/NANO, flush=True)
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key or not key.isascii() or not key.isprintable() or os.getenv("DAW_GEMINI_LIVE") != "1" or os.getenv("CI") or os.getenv("PYTEST_CURRENT_TEST"):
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
    action = Action(id=str(uuid4()), epoch="0"*32)
    context = Context(question=question)
    if lesson:
        from coach.teaching11 import INSTRUCTION, VERSION, TeachingPlan, verify
        audit, answer = await generate(
            db, action, context, instruction=VERSION+"\n"+INSTRUCTION, response=TeachingPlan,
            validate=lambda plan: verify(context, plan), auto=True,
        )
    else:
        audit, answer = await generate(db, action, context, auto=True)
    print(audit.model_dump_json())
    return 0 if answer and audit.status == "applied" else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lesson", action="store_true", help="Kiểm hợp đồng giảng bài với một câu EQ cố định.")
    raise SystemExit(asyncio.run(main(parser.parse_args().lesson)))
