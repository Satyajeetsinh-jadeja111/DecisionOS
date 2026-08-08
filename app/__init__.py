"""DecisionOS application monolith.

Both runtimes import this single package:
- ``api``    → ``app.main:app`` (FastAPI)
- ``worker`` → ``python -m app.worker``

See docs-v2/03-architecture.md and docs-v2/15-folder-structure.md (ADR-0001).
"""
