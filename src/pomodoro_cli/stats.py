"""Aggregate statistics over recorded pomodoro sessions."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta

from .timer import Session, SessionKind


@dataclass(frozen=True)
class Stats:
    total_work_sessions: int
    total_work_minutes: int
    today_work_sessions: int
    today_work_minutes: int
    this_week_work_sessions: int
    this_week_work_minutes: int
    current_streak_days: int


def _parse_date(iso_timestamp: str) -> date:
    return datetime.fromisoformat(iso_timestamp).date()


def _week_start(d: date) -> date:
    """Return the Monday of the week containing d."""
    return d - timedelta(days=d.weekday())


def compute_stats(sessions: list[Session], today: date | None = None) -> Stats:
    """Compute summary statistics from a list of sessions.

    `today` can be injected for deterministic testing; defaults to the
    real current date (UTC-based, matching how sessions are timestamped).
    """
    if today is None:
        today = datetime.now(UTC).date()

    work_sessions = [s for s in sessions if s.kind == SessionKind.WORK]

    total_work_sessions = len(work_sessions)
    total_work_minutes = sum(s.duration_minutes for s in work_sessions)

    today_sessions = [s for s in work_sessions if _parse_date(s.completed_at) == today]
    today_work_sessions = len(today_sessions)
    today_work_minutes = sum(s.duration_minutes for s in today_sessions)

    week_start = _week_start(today)
    this_week_sessions = [
        s for s in work_sessions if _parse_date(s.completed_at) >= week_start
    ]
    this_week_work_sessions = len(this_week_sessions)
    this_week_work_minutes = sum(s.duration_minutes for s in this_week_sessions)

    days_with_session = {_parse_date(s.completed_at) for s in work_sessions}
    streak = 0
    cursor = today
    while cursor in days_with_session:
        streak += 1
        cursor -= timedelta(days=1)

    return Stats(
        total_work_sessions=total_work_sessions,
        total_work_minutes=total_work_minutes,
        today_work_sessions=today_work_sessions,
        today_work_minutes=today_work_minutes,
        this_week_work_sessions=this_week_work_sessions,
        this_week_work_minutes=this_week_work_minutes,
        current_streak_days=streak,
    )
