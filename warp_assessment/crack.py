from __future__ import annotations

from pathlib import Path
from typing import Callable

from .http_client import AuthSuccess, brute_force_password_sequential


def read_dictionary(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def crack_from_dict(
    *,
    dict_path: Path,
    username: str,
    rate_limit_per_sec: float = 10.0,
    progress_every: int = 50,
    progress: Callable[[str], None] | None = None,
) -> AuthSuccess:
    candidates = read_dictionary(dict_path)
    return brute_force_password_sequential(
        username=username,
        candidates=candidates,
        rate_limit_per_sec=rate_limit_per_sec,
        progress_every=progress_every,
        progress=progress,
    )
