from __future__ import annotations

from pathlib import Path
from typing import Iterable


BASE_WORD = "password"

# For each character, define allowed substitutions.
# - every character can be lowercase or uppercase
# - additionally: a -> @, s -> 5, o -> 0
_SUBS = {
    "a": ["a", "A", "@"],
    "s": ["s", "S", "5"],
    "o": ["o", "O", "0"],
}


def iter_candidates(word: str = BASE_WORD) -> Iterable[str]:
    """Yield all permutations for the given `word`.

    Rules:
    - Each character can be lower/upper.
    - If character is a/s/o (case-insensitive), it can also be replaced by @/5/0.

    Deterministic order: left-to-right cartesian product.
    """

    pools: list[list[str]] = []
    for ch in word:
        key = ch.lower()
        if key in _SUBS:
            pools.append(_SUBS[key])
        else:
            pools.append([key, key.upper()])

    # Cartesian product without importing itertools.product? itertools is standard; use it.
    from itertools import product

    for tup in product(*pools):
        yield "".join(tup)


def generate_dictionary_file(out_path: Path, word: str = BASE_WORD) -> int:
    """Generate `dict.txt` with one candidate per line. Returns count."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    count = 0
    with out_path.open("w", encoding="utf-8", newline="\n") as f:
        for cand in iter_candidates(word):
            f.write(cand)
            f.write("\n")
            count += 1

    return count
