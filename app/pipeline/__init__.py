"""The four-role AI pipeline: Planner -> Research -> Reasoning+Verification ->
Report Generator (ADR-0007), driven by a DB-backed state machine (ADR-0014).

Entry point: ``app.pipeline.runner.execute_run(run_id, org_id)`` — called by the
worker (from the Redis queue) and directly by integration/E2E tests. Submodules are
imported directly (not re-exported here) to avoid an import cycle with the runner.
"""
