from pathlib import Path

from pomodoro_cli.storage import append_session, load_history, save_history
from pomodoro_cli.timer import Session, SessionKind


def _make_session(minutes: int = 25, when: str = "2026-08-10T12:00:00+00:00") -> Session:
    return Session(kind=SessionKind.WORK, duration_minutes=minutes, completed_at=when)


def test_load_history_returns_empty_list_when_file_missing(tmp_path: Path) -> None:
    path = tmp_path / "history.json"
    assert load_history(path) == []


def test_save_and_load_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "history.json"
    sessions = [_make_session(25), _make_session(5, "2026-08-10T12:30:00+00:00")]
    save_history(sessions, path)
    loaded = load_history(path)
    assert loaded == sessions


def test_append_session_adds_to_existing_history(tmp_path: Path) -> None:
    path = tmp_path / "nested" / "history.json"
    append_session(_make_session(25), path)
    append_session(_make_session(5), path)
    loaded = load_history(path)
    assert len(loaded) == 2
    assert loaded[0].duration_minutes == 25
    assert loaded[1].duration_minutes == 5


def test_save_history_creates_parent_directories(tmp_path: Path) -> None:
    path = tmp_path / "a" / "b" / "history.json"
    save_history([_make_session()], path)
    assert path.exists()
