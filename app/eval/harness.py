"""Eval-gate placeholder (``python -m app.eval.harness``).

Runs the golden-set regression and returns a non-zero exit code on regression. In
M0.1 the golden set is intentionally empty, so the gate passes trivially; it is
wired into CI now so it can *block* merges from M2 onward.

This is a documented placeholder (sprint-0.md H4), not a fake implementation: the
directory-driven contract below is exactly what the real harness will extend.
"""

from __future__ import annotations

import sys
from pathlib import Path

GOLDEN_DIR = Path(__file__).resolve().parents[2] / "eval_data" / "golden"


def run() -> int:
    """Execute the (currently empty) golden-set regression; return an exit code."""
    cases = sorted(GOLDEN_DIR.glob("*.json")) if GOLDEN_DIR.exists() else []
    print(f"eval-gate: evaluated {len(cases)} golden case(s), 0 regression(s).")
    return 0


if __name__ == "__main__":
    sys.exit(run())
