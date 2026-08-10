from datetime import date

from pomodoro_cli.stats import compute_stats
from pomodoro_cli.timer import Session, SessionKind


def _work(minutes: int, iso_date: str) -> Session:
    return Session(kind=SessionKind.WORK, duration_minutes=minutes, completed_at=f"{iso_date}T09:00:00+00:00")


def _break(minutes: int, iso_date: str) -> Session:
    return Session(
        kind=SessionKind.SHORT_BREAK, duration_minutes=minutes, completed_at=f"{iso_date}T09:30:00+00:00"
    )


def test_compute_stats_counts_only_work_sessions() -> None:
    sessions = [_work(25, "2026-08-10"), _break(5, "2026-08-10")]
    stats = compute_stats(sessions, today=date(2026, 8, 10))
    assert stats.total_work_sessions == 1
    assert stats.total_work_minutes == 25


def test_compute_stats_today_vs_other_days() -> None:
    sessions = [_work(25, "2026-08-09"), _work(25, "2026-08-10"), _work(25, "2026-08-10")]
    stats = compute_stats(sessions, today=date(2026, 8, 10))
    assert stats.today_work_sessions == 2
    assert stats.today_work_minutes == 50
    assert stats.total_work_sessions == 3


def test_compute_stats_this_week_uses_monday_start() -> None:
    # 2026-08-10 is a Monday; 2026-08-09 (Sunday) is the previous week.
    sessions = [_work(25, "2026-08-09"), _work(25, "2026-08-10"), _work(25, "2026-08-12")]
    stats = compute_stats(sessions, today=date(2026, 8, 12))
    assert stats.this_week_work_sessions == 2
    assert stats.this_week_work_minutes == 50


def test_compute_stats_streak_counts_consecutive_days_ending_today() -> None:
    sessions = [
        _work(25, "2026-08-08"),
        _work(25, "2026-08-09"),
        _work(25, "2026-08-10"),
    ]
    stats = compute_stats(sessions, today=date(2026, 8, 10))
    assert stats.current_streak_days == 3


def test_compute_stats_streak_breaks_on_gap() -> None:
    sessions = [_work(25, "2026-08-08"), _work(25, "2026-08-10")]
    stats = compute_stats(sessions, today=date(2026, 8, 10))
    # 2026-08-09 has no session, so the streak ending today is just 1 day.
    assert stats.current_streak_days == 1


def test_compute_stats_streak_zero_when_no_session_today() -> None:
    sessions = [_work(25, "2026-08-08")]
    stats = compute_stats(sessions, today=date(2026, 8, 10))
    assert stats.current_streak_days == 0


def test_compute_stats_empty_history() -> None:
    stats = compute_stats([], today=date(2026, 8, 10))
    assert stats.total_work_sessions == 0
    assert stats.current_streak_days == 0
