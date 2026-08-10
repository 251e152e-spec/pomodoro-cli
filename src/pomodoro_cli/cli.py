"""Command-line interface for pomodoro-cli.

Examples
--------
Run 4 work/break cycles with default timings (25/5/15 minutes)::

    pomodoro start --cycles 4

Run a single 25-minute work session with a 5-minute break, custom timings::

    pomodoro start --cycles 1 --work 30 --short-break 10

Check today's / this week's progress::

    pomodoro stats

See recent history::

    pomodoro history --limit 10
"""

from __future__ import annotations

import sys

import click

from . import stats as stats_module
from . import storage
from .timer import SessionKind, run_pomodoro_cycle


@click.group()
@click.version_option()
def main() -> None:
    """pomodoro-cli: a simple pomodoro timer with local history tracking."""


@main.command("start")
@click.option("--cycles", type=int, default=4, show_default=True, help="Number of work cycles")
@click.option("--work", type=int, default=25, show_default=True, help="Work minutes")
@click.option("--short-break", type=int, default=5, show_default=True, help="Short break minutes")
@click.option("--long-break", type=int, default=15, show_default=True, help="Long break minutes")
@click.option(
    "--cycles-before-long-break",
    type=int,
    default=4,
    show_default=True,
    help="Work cycles between long breaks",
)
def start(
    cycles: int, work: int, short_break: int, long_break: int, cycles_before_long_break: int
) -> None:
    """Start a pomodoro session, logging each completed session to history."""

    def on_complete(session):  # type: ignore[no-untyped-def]
        storage.append_session(session)

    click.echo(f"{cycles}サイクルのポモドーロを開始します（Ctrl+Cで中断できます）")
    try:
        run_pomodoro_cycle(
            n_cycles=cycles,
            work_minutes=work,
            short_break_minutes=short_break,
            long_break_minutes=long_break,
            cycles_before_long_break=cycles_before_long_break,
            on_session_complete=on_complete,
        )
    except KeyboardInterrupt:
        click.echo("\n中断しました。ここまでの記録は保存されています。")
        sys.exit(0)
    click.echo("お疲れさまでした！")


@main.command("stats")
def show_stats() -> None:
    """Show today's / this week's / all-time progress and current streak."""
    sessions = storage.load_history()
    s = stats_module.compute_stats(sessions)
    click.echo(f"今日:     {s.today_work_sessions} セッション / {s.today_work_minutes} 分")
    click.echo(
        f"今週:     {s.this_week_work_sessions} セッション / {s.this_week_work_minutes} 分"
    )
    click.echo(f"合計:     {s.total_work_sessions} セッション / {s.total_work_minutes} 分")
    click.echo(f"連続日数: {s.current_streak_days} 日")


@main.command("history")
@click.option("--limit", type=int, default=20, show_default=True, help="Number of entries to show")
def history(limit: int) -> None:
    """Show the most recent sessions."""
    sessions = storage.load_history()
    if not sessions:
        click.echo("まだ記録がありません。`pomodoro start` を実行してみてください。")
        return
    labels = {
        SessionKind.WORK: "作業",
        SessionKind.SHORT_BREAK: "小休憩",
        SessionKind.LONG_BREAK: "長休憩",
    }
    for session in sessions[-limit:]:
        click.echo(
            f"{session.completed_at}  {labels[session.kind]:>4}  {session.duration_minutes}分"
        )


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
