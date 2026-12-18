"""Local progress evidence grouped by curriculum area and observation window."""
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from .assessments import PracticeEvidence, practice_evidence
from .abx_history import Period as ABXPeriod, periods as abx_periods
from .ear_training import SCHEMA, TOPICS, listening_totals
from .imitation import LESSONS
from .history import database
from .lesson_checks import CHECKS, DAY_SCHEMA, REVISION, responses
from .progress import LessonProgress, load_progress
from .weekly import study_days, utc_start


AREAS = {
    "Nhạc lý": ("pulse", "keys", "sevenths", "reharm", "modes", "modulation", "substitution"),
    "Piano và keyboard": ("piano_triads", "reading", "voice_leading", "band_keys", "improvisation",
                          "finger_crossing", "broken_chords", "lead_sheet_comp", "keyboard_timing",
                          "piano_velocity", "piano_gate", "piano_pedal"),
    "Sử dụng DAW": ("signal_flow", "midi_edit", "routing"),
    "Sản xuất âm nhạc": ("groove", "sound_design", "melody", "arrangement", "demo_qc",
                          "bass_808", "sample_chop", "hook_writing", "countermelody", "transitions"),
    "Sản xuất vocal": ("vocal_comp", "vocal_edit", "mic_placement", "vocal_eq", "de_essing",
                      "delay_throw", "vocal_arrangement"),
    "Mixing": ("gain_staging", "level_balance", "spectrum", "eq", "compression", "space", "bus_mix",
               "transient_shape", "sidechain", "stereo_width", "mix_automation", "reference_mix", "saturation"),
    "Mastering": ("mastering", "crest_factor", "intersample_peak", "limiter_chain", "translation", "export_qc"),
    "Kinh doanh âm nhạc": ("sample_log", "release_plan", "rights_inventory", "sample_terms",
                           "song_credits", "distribution", "portfolio_case"),
}


@dataclass(frozen=True)
class AreaProgress:
    area: str
    lessons: int
    studied: int
    practiced: int
    answered: int
    correct: int
    reviewed: int
    independent: int
    confirmed: int
    revisit: tuple[str, ...]
    awaiting_review: tuple[str, ...]


@dataclass(frozen=True)
class QuizPeriod:
    skill: str
    days: int
    clean: int
    corrected: int
    unresolved: int
    repeats: int
    clean_repeats: int


def quiz_period(path: Path, start: date, end: date) -> list[QuizPeriod]:
    """Count distinct local days. The first recorded attempt can precede this period."""
    with database(path) as conn:
        conn.execute(DAY_SCHEMA)
        rows = conn.execute("""WITH earliest AS (
                SELECT skill, min(day) AS first_day FROM quiz_days WHERE revision=? GROUP BY skill
            )
            SELECT q.skill, count(*), sum(1-had_error), sum(had_error * last_correct),
                   sum(1-last_correct), sum(day>first_day), sum((day>first_day)*(1-had_error))
            FROM quiz_days q JOIN earliest e ON q.skill=e.skill
            WHERE q.revision=? AND q.day BETWEEN ? AND ?
            GROUP BY q.skill ORDER BY q.skill""", (REVISION, REVISION, start.isoformat(), end.isoformat()))
        return [QuizPeriod(*row) for row in rows if row[0] in CHECKS]


@dataclass(frozen=True)
class EarPeriod:
    topic: str
    level: int
    days: int
    first_pass: int
    previous_days: int
    previous_first_pass: int
    after_miss: int
    recovered: int


def ear_period(path: Path, start: date, end: date) -> list[EarPeriod]:
    """Compare first attempts on distinct Vietnam days, at the same difficulty."""
    previous = start - timedelta(days=(end-start).days+1)
    with database(path) as conn:
        conn.execute(SCHEMA)
        rows = conn.execute("""
            WITH numbered AS (
                SELECT topic, level, date(saved, '+7 hours') AS day, answer=correct AS passed,
                       row_number() OVER (
                           PARTITION BY topic, level, date(saved, '+7 hours') ORDER BY saved, trial
                       ) AS position
                FROM ear_attempts WHERE saved < :stop
            ), daily AS (
                SELECT topic, level, day, passed,
                       lag(passed) OVER (PARTITION BY topic,level ORDER BY day) AS prior
                FROM numbered WHERE position=1 AND day IS NOT NULL
            )
            SELECT topic, level+1, sum(day>=:start), sum((day>=:start)*passed),
                   sum(day<:start), sum((day<:start)*passed),
                   sum(day>=:start AND prior IS 0), sum(day>=:start AND prior IS 0 AND passed)
            FROM daily WHERE day>=:previous
            GROUP BY topic, level HAVING sum(day>=:start)>0 ORDER BY topic, level
        """, {"stop": utc_start(end + timedelta(days=1)), "start": start.isoformat(),
              "previous": previous.isoformat()})
        return [EarPeriod(*row) for row in rows if row[0] in TOPICS or row[0] in LESSONS]


@dataclass(frozen=True)
class LearnerReport:
    start: str
    end: str
    days: int
    logged: int
    active: int
    minutes: int
    listening: list[tuple[str, int, int]]
    imitation: list[tuple[str, int, int]]
    areas: list[AreaProgress]
    quizzes: list[QuizPeriod]
    ear_days: list[EarPeriod]
    practical: list[PracticeEvidence]
    abx: list[ABXPeriod] | None


def area_progress(progress: dict[str, LessonProgress], answers: dict[str, str],
                  reviews: dict[str, tuple[int, int, bool]]) -> list[AreaProgress]:
    rows = []
    for area, skills in AREAS.items():
        entries = {skill: progress.get(skill, LessonProgress()) for skill in skills}
        attempted = [skill for skill in skills if skill in answers]
        revisit = tuple(key for key in attempted if answers[key] != CHECKS[key].answer)
        evidence = {key: reviews.get(key, (0, 0, False)) for key in skills}
        rows.append(AreaProgress(
            area=area, lessons=len(skills), studied=sum(item.studied for item in entries.values()),
            practiced=sum(item.practiced for item in entries.values()), answered=len(attempted),
            correct=len(attempted)-len(revisit), reviewed=sum(total > 0 for total, _, _ in evidence.values()),
            independent=sum(count > 0 for _, count, _ in evidence.values()),
            confirmed=sum(confirmed for _, _, confirmed in evidence.values()), revisit=revisit,
            awaiting_review=tuple(key for key in skills if entries[key].practiced and not evidence[key][0])))
    return rows


def learner_report(path: Path, today: date, days: int) -> LearnerReport:
    if days not in (7, 28):
        raise ValueError("Chọn 7 hoặc 28 ngày.")
    start = today - timedelta(days=days-1)
    logged = [day.actual for day in study_days(path, start, days) if day.actual is not None]
    totals = listening_totals(path, start, today + timedelta(days=1))
    records = practice_evidence(path)
    summary = {k: (r.versions, r.independent, r.confirmed) for k, r in records.items()}
    try:
        abx = abx_periods(path, start, today)
    except ValueError:
        abx = None
    return LearnerReport(
        start.isoformat(), today.isoformat(), days, len(logged), sum(value > 0 for value in logged),
        sum(logged), [row for row in totals if row[0] not in LESSONS],
        [row for row in totals if row[0] in LESSONS],
        area_progress(load_progress(path), responses(path), summary),
        quiz_period(path, start, today), ear_period(path, start, today), list(records.values()), abx)
