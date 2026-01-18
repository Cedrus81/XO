"""Persistence helpers for the XO project.
    This module handles file I/O related to game state and history.
Responsibilities:
- Save/Load current game state as a binary pickle file (`savegame.dat`)
- Append/read a simple CSV-like text history file (`history.txt`)

This module intentionally has no turtle/UI code.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional
import pickle


@dataclass(frozen=True)
class Paths:
    """File paths used by the game (save + history)."""
    save_path: Path
    history_path: Path


def make_paths(base_dir: Path) -> Paths:
    """Create `Paths` for a given project directory."""
    return Paths(
        save_path=base_dir / "savegame.dat",
        history_path=base_dir / "history.txt",
    )


def safe_name(value: Any, default: str) -> str:
    """Normalize a user-provided name from turtle dialogs.

    Turtle's `textinput()` may return `None` (cancel) or an empty string.
    This function ensures we always end up with a usable name.
    """
    if value is None:
        return default
    text = str(value).strip()
    return text if text else default


def append_history(history_path: Path, player1: str, player2: str, winner_name: str) -> None:
    """Append one game result line to the history file.

    Format: player1,player2,winner\n
    """
    line = f"{player1},{player2},{winner_name}\n"
    with open(history_path, "a", encoding="utf-8") as f:
        f.write(line)


def read_history(history_path: Path) -> Optional[str]:
    """Read the history file as a string (or return None if missing/empty)."""
    if not history_path.exists():
        return None
    content = history_path.read_text(encoding="utf-8").strip()
    return content or None


def save_pickle(save_path: Path, state: dict) -> None:
    """Serialize a state dictionary to `save_path` using pickle."""
    with open(save_path, "wb") as f:
        pickle.dump(state, f)


def load_pickle(save_path: Path) -> Optional[dict]:
    """Load and return the pickle state dictionary (or None if missing)."""
    if not save_path.exists():
        return None
    with open(save_path, "rb") as f:
        return pickle.load(f)
