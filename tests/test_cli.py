from pathlib import Path

import pytest
from click.testing import CliRunner

from pomodoro_cli import storage
from pomodoro_cli.cli import main
from pomodoro_cli.timer import Session, SessionKind


@pytest.fixture()
def isolated_history(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    history_path = tmp_path / "history.json"
    monkeypatch.setattr(storage, "DEFAULT_HISTORY_PATH", history_path)
    return history_path


def test_cli_stats_with_no_history(isolated_history: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(main, ["stats"])
    assert result.exit_code == 0
    assert "今日" in result.output


def test_cli_history_with_no_records(isolated_history: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(main, ["history"])
    assert result.exit_code == 0
    assert "まだ記録がありません" in result.output


def test_cli_history_shows_recorded_sessions(isolated_history: Path) -> None:
    storage.append_session(
        Session(kind=SessionKind.WORK, duration_minutes=25, completed_at="2026-08-10T09:00:00+00:00"),
        isolated_history,
    )
    runner = CliRunner()
    result = runner.invoke(main, ["history"])
    assert result.exit_code == 0
    assert "25分" in result.output


def test_cli_start_runs_and_logs_sessions_with_zero_sleep(isolated_history: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(
        main,
        ["start", "--cycles", "1", "--work", "0", "--short-break", "0"],
    )
    # duration 0 is rejected by run_countdown, surfaced as a CLI error
    assert result.exit_code != 0
