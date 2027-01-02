"""Serve the built classroom on loopback. Never default to the V1 library."""
import asyncio
from datetime import datetime
import os
from pathlib import Path
import sqlite3
from urllib.parse import unquote
from starlette.concurrency import run_in_threadpool
from starlette.requests import ClientDisconnect
from coach.audio import MAX_UPLOAD_BYTES

from fastapi import APIRouter, FastAPI, Request, Response, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from coach.curriculum import BY_ID
from coach.first_session import save_session
from coach.weekly import LOCAL_ZONE, add_minutes
from .song38 import song_router
from .projects16 import project_router
from .selfstudy import self_router
from .foundation import router as foundation_router
from .foundation_drills import router as drills_router
from .foundation_journal import journal_router
from .foundation_piece import piece_router
from .studies75 import router as studies_router
from .clap68 import router as clap_router
from .labs37 import router as workshops_router
from . import classroom as service
from . import review, coaching, mix_coach, lessons, midi, studio, analyzer, listening, backups, practice
from coach import abx_history
from . import calendar
from . import projects, starter, daily
from uuid import UUID
from coach import first_session, starter_project
from coach import course
from coach import knowledge
from coach.studio_review import MeterConflict
from .study_catalog import StudyCard, study_cards
from coach.progress import ProgressConflict
from coach.tutor import LocalOllama
from coach.budget11 import Budget, Settings
from coach.gemini11 import Action, Context, Audit, generate


async def cancellable_coach(request: Request, question: mix_coach.Question, a: bytes, b: bytes,
                            start: float, duration: float | None) -> mix_coach.Advice:
    """After consuming the body, interrupt only this request's local inference."""
    client=LocalOllama(cpu_only=question.device=="cpu")

    async def watch() -> None:
        while not client.cancelled:
            # The route has already consumed the request body. Await the ASGI
            # event directly: is_disconnected() cancels its poll before a
            # middleware-wrapped receive can pass an async checkpoint.
            event = await request.receive()
            if event["type"] == "http.disconnect":
                client.cancel()
                return

    monitor=asyncio.create_task(watch())
    try:
        return await run_in_threadpool(coaching.coach,question,a,b,start,duration,client=client)
    finally:
        client.cancel()
        monitor.cancel()
        await asyncio.gather(monitor,return_exceptions=True)


BUILD = Path(__file__).resolve().parents[1] / "frontend" / "dist"


class Minutes(service.Model):
    expected: int | None
    minutes: int = Field(gt=0, le=1440)
    skill: str


def error(status: int, code: str) -> JSONResponse:
    return JSONResponse({"code": code}, status)


def create_app(path: Path) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url="/api/v1/openapi.json")
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
    api = APIRouter(prefix="/api/v1")

    @app.middleware("http")
    async def protect(request: Request, call_next):
        origin = request.headers.get("origin")
        if origin and origin not in {f"http://{request.headers.get('host')}", "http://127.0.0.1:5173"}:
            return error(403, "origin")
        if request.url.path.startswith("/assets/") and not (BUILD/"assets").is_dir():
            return error(503, "build_required")
        if request.method not in {"GET", "HEAD"}:
            if request.headers.get("x-classroom") != "1":
                return error(403, "local_only")
            size = request.headers.get("content-length", "")
            limit=MAX_UPLOAD_BYTES if request.url.path in {"/api/v1/analyze","/api/v1/stems"} else 65536
            if request.url.path == "/api/v1/inspect14":
                limit=64*1024**2
            if request.url.path in {"/api/v1/pair","/api/v1/mix-coach","/api/v1/studio-review"}:
                limit=2*MAX_UPLOAD_BYTES
            if request.url.path=="/api/v1/studio-review":
                try:
                    item=review.Submission.model_validate_json(unquote(request.headers.get("x-review","")))
                except ValueError:
                    return error(422,"invalid")
                if item.kind=="reference":
                    limit=1024*1024
                if item.kind in {"groove","voicing"}:
                    limit=512*1024
            if request.url.path.startswith(("/api/v1/studies/","/api/v1/practice-memory")) or request.url.path=="/api/v1/self/groove":
                limit=1024*1024
            if request.url.path=="/api/v1/practice-memory/drill/balance":
                limit=32*1024**2
            if request.url.path in {"/api/v1/clap/take", "/api/v1/self/keys"}:
                limit=512*1024
            if request.url.path in {"/api/v1/clap/wave", "/api/v1/self/wave", "/api/v1/self/spectrum", "/api/v1/self/levels"}:
                limit=MAX_UPLOAD_BYTES
            if request.url.path in {"/api/v1/production/save", "/api/v1/songs", "/api/v1/self/save", "/api/v1/projects16/save", "/api/v1/projects16/guide"}:
                limit=256*1024
            if request.url.path.startswith("/api/v1/midi/region"):
                limit=1024*1024
            if request.url.path in {"/api/v1/production/import","/api/v1/production/validate"}:
                limit=8*1024**2
            if request.url.path=="/api/v1/recover":
                limit=128*1024**2
            if request.url.path=="/api/v1/delivery":
                limit=32*1024**2+65536
            if request.url.path=="/api/v1/course":
                limit=4*1024**2
            if not size.isdecimal() or len(size)>9 or int(size)>limit:
                return error(413, "size")
        response = await call_next(request)
        if request.url.path.startswith(("/learn/foundation","/learn/self","/learn/try","/learn/demo","/learn/brief","/studio/paid","/studio/free")):
            response.headers["Content-Security-Policy"] = "connect-src 'self'; media-src 'self' blob:; font-src 'self'; img-src 'self' data: blob:"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(ClientDisconnect)
    async def cancelled_upload(_: Request, exc: ClientDisconnect) -> JSONResponse:
        # Leaving a workspace may cancel the body stream before validation.
        return error(499, "client_disconnected")

    @app.exception_handler(sqlite3.Error)
    async def storage(_: Request, exc: Exception) -> JSONResponse:
        return error(503, "library")

    @app.exception_handler(ProgressConflict)
    @app.exception_handler(service.Conflict)
    async def conflict(_: Request, exc: Exception) -> JSONResponse:
        return error(409, "conflict")

    @app.exception_handler(MeterConflict)
    async def mixed_meter(_: Request, exc: MeterConflict) -> JSONResponse:
        return error(422, "mixed_meter")

    @app.exception_handler(RequestValidationError)
    @app.exception_handler(ValueError)
    async def invalid(_: Request, exc: Exception) -> JSONResponse:
        return error(422, "invalid")

    @api.get("/health")
    def health() -> dict[str, int]:
        service.migrate(path)
        return {"schema": 1}

    @api.get("/home")
    def home() -> service.Library:
        service.migrate(path)
        return service.library(path)

    @app.exception_handler(daily.MissingPlayback)
    async def missing_playback(_: Request, exc: Exception) -> JSONResponse:
        return error(422, "playback_required")

    @api.post("/daily/{key}/played")
    def played(key: UUID, item: daily.Playback) -> daily.DailyTrial:
        return daily.trial(path, key, playback=item)

    @api.post("/daily/{key}")
    def daily_trial(key: UUID, item: daily.DailyAnswer | None = None) -> daily.DailyTrial:
        return daily.trial(path, key, item)

    @api.get("/daily/{key}/{source}")
    def daily_audio(key: UUID, source: str) -> Response:
        return Response(daily.wave(path,key,source), media_type="audio/wav")

    @api.get("/starter")
    def first_lesson() -> starter.Starter:
        return starter.read(first_session.load_session(path))

    @api.put("/starter")
    def save_first_lesson(item: starter.StarterUpdate) -> starter.Starter:
        return starter.update(path, item)

    @api.get("/starter/project.zip")
    def starter_kit() -> Response:
        return Response(starter_project.project_zip(), media_type="application/zip")

    @api.get("/starter/{version}.wav")
    def starter_wav(version: str) -> Response:
        if version not in ("A", "B"):
            raise ValueError
        return Response(first_session.starter_audio(version == "B"), media_type="audio/wav")

    @api.put("/draft")
    def draft(item: service.Draft) -> service.Draft:
        return service.save(path, item)

    @api.post("/attempts")
    def submit(item: service.Submission) -> service.Result:
        return service.submit(path, item)

    @api.put("/goal/{skill}")
    def goal(skill: str) -> dict[str, str]:
        if skill not in BY_ID:
            raise ValueError
        save_session(path, {"target":skill})
        return {"goal": skill}

    @api.post("/minutes")
    def minutes(item: Minutes) -> dict[str, int]:
        return {"total": add_minutes(path, datetime.now(LOCAL_ZONE).date(),
                                     item.minutes, item.expected, skill=item.skill)}

    def checked(skill: str) -> str:
        if skill not in BY_ID:
            raise HTTPException(404, "missing")
        return skill

    @api.get("/lessons/{skill}")
    def detail(skill: str) -> lessons.Detail:
        return lessons.read(path,checked(skill))

    @api.put("/lessons/{skill}")
    def update(skill: str, value: lessons.Notes) -> lessons.Notes:
        return lessons.save(path,checked(skill),value)

    @api.post("/lessons/{skill}/answer")
    def answer(skill: str, item: lessons.Response) -> lessons.Explanation:
        return lessons.answer(path,checked(skill),item)

    @api.get("/lessons/{skill}/audio")
    def audio(skill: str) -> Response:
        return Response(lessons.audio(checked(skill)),media_type="audio/wav")

    @api.get("/exercises/{key}")
    def exercise(key: str) -> service.Exercise:
        if key not in service.LESSONS:
            raise HTTPException(404,"missing")
        return service.exercise(path,key)

    @api.put("/exercises/{key}")
    def save_exercise(key: str, item: service.Draft) -> service.Draft:
        return service.save(path,item,key)

    @api.post("/midi")
    async def read_midi(request: Request) -> service.Score:
        return await run_in_threadpool(midi.decode, await request.body())

    @api.post("/midi/region")
    async def read_region(request: Request) -> midi.MidiRegion:
        return await run_in_threadpool(midi.read_region, await request.body())

    @api.post("/midi/region/export")
    def write_region(score: midi.PracticeScore) -> Response:
        return Response(midi.write_region(score),media_type="audio/midi")

    @api.post("/midi/export")
    def write_midi(score: service.Score) -> Response:
        return Response(midi.encode(score),media_type="audio/midi")

    def mission(key: str) -> str:
        if key not in studio.MISSIONS:
            raise HTTPException(404,"missing")
        return key

    @api.get("/studio/{key}")
    def room(key: str, style: str="R&B") -> studio.Room:
        return studio.room(path,mission(key),style)

    @api.put("/studio/{key}")
    def room_save(key: str, item: studio.State) -> studio.State:
        return studio.save(path,mission(key),item)

    @api.post("/studio/{key}/check")
    def room_check(key: str, item: studio.Check) -> studio.Outcome:
        return studio.check(path,mission(key),item)

    @api.post("/studio/export/midi")
    def room_export(item: studio.Project) -> Response:
        return Response(studio.export(item),media_type="audio/midi")

    @api.post("/studio/import/midi")
    async def song_import(request: Request, style: str) -> studio.Project:
        return await run_in_threadpool(studio.import_song, await request.body(), style)

    @api.post("/studio/import/project")
    def project_import(item: studio.Project) -> studio.Project:
        return item

    @api.post("/review-guidance")
    def review_guidance(settings: review.ReviewContext) -> review.Guidance:
        return review.guidance(settings)

    @api.post("/review-listen")
    def review_prompt(settings: review.ReviewContext) -> str:
        return review.listening_prompt(settings)

    @api.post("/studio-review")
    async def studio_review(request: Request, size: int) -> review.ReviewResult:
        settings=review.Submission.model_validate_json(unquote(request.headers.get("x-review","")))
        raw=await request.body()
        if not 0<size<=len(raw) or ((size<len(raw))!=(settings.kind in {"lowend","vocal","reference","melody"})):
            raise ValueError("size")
        result=await run_in_threadpool(review.review,settings,raw[:size],raw[size:])
        if request.headers.get("x-coach-action"):
            from .review11 import studio
            from hashlib import sha256
            revision=sha256(settings.model_dump_json().encode()+str(size).encode())
            revision.update(raw)
            await studio(request,result,revision.hexdigest()[:20],settings.kind)
        return result

    @api.get("/study-cards", response_model_exclude_none=True)
    def study_list(include_terms: bool = False, include_daw: bool = False,
                   include_listening: bool = False) -> list[StudyCard]:
        return study_cards(knowledge.DEFAULT, include_terms=include_terms, include_daw=include_daw,
                           include_listening=include_listening)

    from collections import OrderedDict
    from . import teacher15
    app.state.tickets15=OrderedDict()
    app.state.sessions15=OrderedDict()
    api.include_router(teacher15.router)
    app.state.library11 = path

    @api.get("/coach-settings")
    def coach_settings() -> dict:
        return {**Budget(app.state.library11).status(), "configured": bool(os.getenv("GEMINI_API_KEY", "").strip())}

    @api.post("/coach-settings")
    def save_settings(settings: Settings) -> dict:
        if getattr(app.state,"trial12",None):
            raise HTTPException(403,"Read only")
        if settings.provider == "gemini" and not settings.consent:
            raise HTTPException(422, "Cần đồng ý trước khi chọn Gemini.")
        Budget(path).status(settings)
        if settings.provider!="gemini":
            teacher15.quota.revoke(Budget(path),"daily")
        return coach_settings()

    @api.post("/coach-check")
    async def check_connection(action: Action, request: Request) -> Audit:
        if getattr(app.state,"trial12",None):
            raise HTTPException(403,"Read only")
        audit, _ = await generate(path, action, Context(question="Check connection"),
                                  disconnected=request.is_disconnected)
        return audit

    @api.post("/coach-input")
    def coach_input(item: mix_coach.Question) -> bool:
        return coaching.needs_audio(item)

    @api.post("/mix-coach")
    async def ask_coach(request: Request, size: int, start: float=0, duration: float | None=None) -> mix_coach.Advice:
        raw=await request.body()
        if not 0 <= size <= len(raw) or max(size,len(raw)-size)>MAX_UPLOAD_BYTES:
            raise ValueError("size")
        question=mix_coach.Question.model_validate_json(unquote(request.headers.get("x-question","")))
        from coach.agent12 import on
        prior=None
        if not raw and request.headers.get("x-teacher15")=="preview":
            question,prior=teacher15.written(request,question)
        if (question.local or on()) and question.context=="studio":
            result=await cancellable_coach(request,question,raw[:size],raw[size:],start,duration)
        else:
            result=await run_in_threadpool(coaching.coach,question,raw[:size],raw[size:],start,duration)
        if request.headers.get("x-teacher15")=="preview" and not question.cloud:
            try:
                ticket=await run_in_threadpool(teacher15.draft,question,result)
                result.teacher15=teacher15.chat_preview(request,question,result,ticket,prior)
            except (ValueError,OSError,KeyError,sqlite3.Error,TypeError):
                result.teacher15=None
        if question.cloud:
            from .lesson11 import augment
            return await augment(request,question,result,app.state.library11)
        return result

    @api.post("/analyze")
    async def analyze(request: Request, start: float=0, duration: float | None=None,
                      end: bool=False, save: bool=False) -> analyzer.Analysis:
        labels=None
        if save:
            labels=(unquote(request.headers.get("x-project","")),unquote(request.headers.get("x-version","")))
        return await run_in_threadpool(analyzer.measure,await request.body(),start,duration,end,path,labels)

    @api.get("/versions")
    def versions() -> list[analyzer.Version]:
        return analyzer.versions(path)

    @api.post("/pair")
    async def pair(request: Request,split: int,a: float,b: float,length: float,match: bool) -> listening.Pair:
        return await run_in_threadpool(listening.prepare,await request.body(),split,a,b,length,match)

    @api.post("/abx")
    def abx(trial: listening.Trial) -> int:
        return listening.record(path,trial)

    @api.get("/abx")
    def log() -> list[listening.Log]:
        return listening.entries(path)

    @api.post("/abx/import")
    async def csv_import(request: Request) -> bool:
        return await run_in_threadpool(abx_history.save,path,await request.body())

    @api.post("/backup")
    def backup() -> Response:
        return Response(backups.backup(path),media_type="application/zip")

    @api.post("/recover")
    async def recover(request: Request, confirm: str="") -> backups.Snapshot:
        return await run_in_threadpool(backups.recover,path.parent,await request.body(),confirm)

    @api.get("/ear")
    def question(topic: str="Cao độ",index: int | None=None) -> practice.Question:
        return practice.question(path,topic,index)

    @api.get("/ear/audio")
    def ear_audio(topic: str,index: int) -> Response:
        return Response(practice.sound(path,topic,index),media_type="audio/wav")

    @api.post("/ear")
    def listen(item: practice.Answer) -> practice.Question:
        return practice.record(path,item)

    @api.get("/diagnostic")
    def diagnostic() -> list[practice.Domain]:
        return practice.survey(path)

    @api.post("/stems")
    async def stems(request: Request,sizes: str) -> practice.Comparison:
        return await run_in_threadpool(practice.compare,await request.body(),sizes)

    @api.get("/calendar")
    def schedule(day: str="") -> calendar.Calendar:
        return calendar.calendar(path,day)

    @api.put("/calendar/plan")
    def plan(day: str,item: calendar.Plan) -> None:
        calendar.save_plan(path,day,item)

    @api.put("/calendar/target")
    def target(day: str,item: calendar.SaveTarget) -> None:
        calendar.save_target(path,day,item)

    @api.put("/calendar/journal")
    def journal(day: str,item: calendar.Journal) -> None:
        calendar.journal(path,day,item)

    @api.get("/calendar/csv")
    def weeks(day: str) -> Response:
        return Response(calendar.csv(path,day),media_type="text/csv")

    @api.get("/portfolio")
    def catalog() -> projects.Catalog:
        return projects.catalog(path)

    @api.put("/portfolio")
    def update_profile(item: projects.Update) -> projects.Catalog:
        return projects.update(path,item)

    @api.get("/course")
    def syllabus() -> list[projects.Syllabus]:
        return projects.syllabus(path)

    @api.post("/course")
    async def import_csv(request: Request) -> int:
        data=await request.body()
        return await run_in_threadpool(course.import_course,path,data.decode("utf-8-sig"))

    @api.post("/delivery")
    async def manifest(request: Request, split: int) -> projects.Receipt:
        return await run_in_threadpool(projects.receipt,await request.body(),split)

    api.include_router(workshops_router)
    api.include_router(song_router(path))
    api.include_router(project_router(path))
    api.include_router(self_router(path))
    api.include_router(foundation_router)
    from .production import production_router
    api.include_router(production_router(path))
    api.include_router(drills_router)
    api.include_router(journal_router(path))
    api.include_router(piece_router(path))
    api.include_router(clap_router(path))
    from .memory13 import router as practice_router
    app.state.practice_library = path
    from .inspect14 import router as inspection_router
    api.include_router(inspection_router)
    api.include_router(practice_router)
    api.include_router(studies_router)
    app.include_router(api)
    # Vite can leave dist temporarily empty while rebuilding the PC client.
    app.mount("/assets", StaticFiles(directory=BUILD/"assets", check_dir=False), name="assets")

    @app.get("/{route:path}", include_in_schema=False)
    def spa(route: str):
        if route.split("/")[0] == "api":
            return error(404, "missing")
        if not (BUILD/"index.html").is_file() or not (BUILD/"assets").is_dir():
            return error(503, "build_required")
        return FileResponse(BUILD/"index.html")

    return app


def factory() -> FastAPI:
    return create_app(Path(os.environ["DAW_LIBRARY"]).resolve())
