# `app.eval`

The evaluation subsystem ([07-evaluation-and-outcomes](../../docs-v2/07-evaluation-and-outcomes.md)).

**M0.1:** `harness.py` is an **empty gate placeholder** (`python -m app.eval.harness`)
that evaluates the golden set in `eval_data/golden/` (currently empty) and exits 0.
It is wired into CI now so it can **block** merges from **M2** onward, when the real
golden datasets, regression, and hallucination checks are built.
