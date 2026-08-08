# `eval_data/`

Versioned evaluation datasets ([07-evaluation-and-outcomes](../docs-v2/07-evaluation-and-outcomes.md)).

- `golden/` — the golden-set regression cases (one `*.json` per case). **Empty in
  M0.1**; populated in **M2.3**. The eval gate (`app.eval.harness`) reads this
  directory and blocks CI on regression once cases exist.

Case format (M2) will be documented here when the first golden case lands.
