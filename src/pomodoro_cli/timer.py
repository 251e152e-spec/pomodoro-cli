"""Core pomodoro timer logic.

Kept free of real ``time.sleep`` calls in its pure functions so that
the countdown behaviour can be unit tested quickly; ``run_countdown``
and ``run_pomodoro_cycle`` accept injectable ``sleep_fn`` / ``tick_fn``
/ ``notify_fn`` callables for both testing and for swapping out how
the app waits and notifies the user in real usage.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import Enum


class SessionKind(str, Enum):
    WORK = "work"
    SHORT_BREAK = "short_break"
    LONG_BREAK = "long_break"


@dataclass(frozen=True)
class Session:
    """A single completed pomodoro session."""

    kind: SessionKind
    duration_minutes: int
    completed_at: str  # ISO 8601 UTC timestamp

    def to_dict(self) -> dict[str, str | int]:
        return {
            "kind": self.kind.value,
            "duration_minutes": self.duration_minutes,
            "completed_at": self.completed_at,
        }

    @staticmethod
    def from_dict(data: dict[str, str | int]) -> Session:
        return Session(
            kind=SessionKind(data["kind"]),
            duration_minutes=int(data["duration_minutes"]),
            completed_at=str(data["completed_at"]),
        )


def _default_tick(seconds_left: int) -> None:  # pragma: no cover - cosmetic
    mins, secs = divmod(seconds_left, 60)
    print(f"\r残り {mins:02d}:{secs:02d}", end="", flush=True)


def _default_notify(message: str) -> None:  # pragma: no cover - cosmetic
    print(f"\n{message}\a")


def run_countdown(
    duration_minutes: int,
    tick_fn: Callable[[int], None] = _default_tick,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> int:
    """Count down from duration_minutes to zero, one second at a time.

    Calls tick_fn once per remaining second (including the initial full
    duration) and sleep_fn(1.0) between ticks. Returns the number of
    ticks performed, which equals duration_minutes * 60.
    """
    if duration_minutes <= 0:
        raise ValueError("duration_minutes must be positive")

    total_seconds = duration_minutes * 60
    ticks = 0
    for seconds_left in range(total_seconds, 0, -1):
        tick_fn(seconds_left)
        sleep_fn(1.0)
        ticks += 1
    return ticks


def build_cycle_plan(
    n_cycles: int,
    work_minutes: int = 25,
    short_break_minutes: int = 5,
    long_break_minutes: int = 15,
    cycles_before_long_break: int = 4,
) -> list[tuple[SessionKind, int]]:
    """Build the ordered (kind, duration_minutes) plan for n_cycles of work.

    Every work session is followed by a short break, except that every
    `cycles_before_long_break`-th work session is followed by a long
    break instead. The plan ends right after the final work session's
    break.
    """
    if n_cycles <= 0:
        raise ValueError("n_cycles must be positive")
    if cycles_before_long_break <= 0:
        raise ValueError("cycles_before_long_break must be positive")

    plan: list[tuple[SessionKind, int]] = []
    for i in range(1, n_cycles + 1):
        plan.append((SessionKind.WORK, work_minutes))
        if i % cycles_before_long_break == 0:
            plan.append((SessionKind.LONG_BREAK, long_break_minutes))
        else:
            plan.append((SessionKind.SHORT_BREAK, short_break_minutes))
    return plan


def run_pomodoro_cycle(
    n_cycles: int,
    work_minutes: int = 25,
    short_break_minutes: int = 5,
    long_break_minutes: int = 15,
    cycles_before_long_break: int = 4,
    sleep_fn: Callable[[float], None] = time.sleep,
    tick_fn: Callable[[int], None] = _default_tick,
    notify_fn: Callable[[str], None] = _default_notify,
    now_fn: Callable[[], datetime] = lambda: datetime.now(UTC),
    on_session_complete: Callable[[Session], None] | None = None,
) -> list[Session]:
    """Run a full plan of work/break sessions, returning completed Sessions.

    `on_session_complete` is called (if given) right after each session
    finishes, e.g. to persist it via `storage.append_session`.
    """
    plan = build_cycle_plan(
        n_cycles, work_minutes, short_break_minutes, long_break_minutes, cycles_before_long_break
    )
    completed: list[Session] = []
    labels = {
        SessionKind.WORK: "作業",
        SessionKind.SHORT_BREAK: "小休憩",
        SessionKind.LONG_BREAK: "長休憩",
    }
    for kind, minutes in plan:
        notify_fn(f"{labels[kind]}開始（{minutes}分）")
        run_countdown(minutes, tick_fn=tick_fn, sleep_fn=sleep_fn)
        session = Session(
            kind=kind, duration_minutes=minutes, completed_at=now_fn().isoformat()
        )
        completed.append(session)
        notify_fn(f"{labels[kind]}終了！")
        if on_session_complete is not None:
            on_session_complete(session)
    return completed
