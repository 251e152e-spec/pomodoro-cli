from datetime import UTC, datetime

import pytest

from pomodoro_cli.timer import (
    Session,
    SessionKind,
    build_cycle_plan,
    run_countdown,
    run_pomodoro_cycle,
)


def test_run_countdown_calls_sleep_and_tick_expected_number_of_times() -> None:
    ticks: list[int] = []
    sleeps: list[float] = []
    total_ticks = run_countdown(
        duration_minutes=1, tick_fn=ticks.append, sleep_fn=sleeps.append
    )
    assert total_ticks == 60
    assert len(ticks) == 60
    assert len(sleeps) == 60
    assert ticks[0] == 60
    assert ticks[-1] == 1


def test_run_countdown_rejects_nonpositive_duration() -> None:
    with pytest.raises(ValueError):
        run_countdown(0)


def test_build_cycle_plan_basic_pattern() -> None:
    plan = build_cycle_plan(n_cycles=2, cycles_before_long_break=4)
    assert plan == [
        (SessionKind.WORK, 25),
        (SessionKind.SHORT_BREAK, 5),
        (SessionKind.WORK, 25),
        (SessionKind.SHORT_BREAK, 5),
    ]


def test_build_cycle_plan_inserts_long_break_on_schedule() -> None:
    plan = build_cycle_plan(n_cycles=4, cycles_before_long_break=2)
    kinds = [kind for kind, _ in plan]
    assert kinds == [
        SessionKind.WORK,
        SessionKind.SHORT_BREAK,
        SessionKind.WORK,
        SessionKind.LONG_BREAK,
        SessionKind.WORK,
        SessionKind.SHORT_BREAK,
        SessionKind.WORK,
        SessionKind.LONG_BREAK,
    ]


def test_build_cycle_plan_rejects_invalid_args() -> None:
    with pytest.raises(ValueError):
        build_cycle_plan(n_cycles=0)
    with pytest.raises(ValueError):
        build_cycle_plan(n_cycles=1, cycles_before_long_break=0)


def test_run_pomodoro_cycle_records_all_sessions_in_order() -> None:
    completed: list[Session] = []
    fixed_now = datetime(2026, 8, 10, 12, 0, tzinfo=UTC)
    sessions = run_pomodoro_cycle(
        n_cycles=2,
        work_minutes=1,
        short_break_minutes=1,
        long_break_minutes=1,
        cycles_before_long_break=4,
        sleep_fn=lambda _seconds: None,
        tick_fn=lambda _seconds_left: None,
        notify_fn=lambda _msg: None,
        now_fn=lambda: fixed_now,
        on_session_complete=completed.append,
    )
    assert [s.kind for s in sessions] == [
        SessionKind.WORK,
        SessionKind.SHORT_BREAK,
        SessionKind.WORK,
        SessionKind.SHORT_BREAK,
    ]
    assert completed == sessions
    assert all(s.completed_at == fixed_now.isoformat() for s in sessions)


def test_session_round_trips_through_dict() -> None:
    session = Session(kind=SessionKind.WORK, duration_minutes=25, completed_at="2026-08-10T12:00:00+00:00")
    restored = Session.from_dict(session.to_dict())
    assert restored == session
