"""Persist pomodoro session history to a local JSON file.

Defaults to ``~/.pomodoro_cli/history.json`` so history survives
between runs, but every function accepts an explicit path for testing
and for anyone who wants to keep history elsewhere.
"""

from __future__ import annotations

import json
from pathlib import Path

from .timer import Session

DEFAULT_HISTORY_PATH = Path.home() / ".pomodoro_cli" / "history.json"


def default_history_path() -> Path:
    return DEFAULT_HISTORY_PATH


def load_history(path: Path | None = None) -> list[Session]:
    """Load all recorded sessions. Returns an empty list if the file
    does not exist yet."""
    if path is None:
        path = DEFAULT_HISTORY_PATH
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    return [Session.from_dict(item) for item in raw]


def save_history(sessions: list[Session], path: Path | None = None) -> None:
    """Overwrite the history file with the given sessions."""
    if path is None:
        path = DEFAULT_HISTORY_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump([s.to_dict() for s in sessions], f, ensure_ascii=False, indent=2)


def append_session(session: Session, path: Path | None = None) -> None:
    """Append a single completed session to the history file."""
    if path is None:
        path = DEFAULT_HISTORY_PATH
    sessions = load_history(path)
    sessions.append(session)
    save_history(sessions, path)
