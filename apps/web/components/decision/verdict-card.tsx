import type { Run } from "../../lib/api";
import { bandLabel, verdictLabel, verdictTone } from "../../lib/format";
import { Badge } from "../ui/badge";
import { Card } from "../ui/card";
import { ConfidenceRing } from "../ui/confidence";

const RING_TONE = {
  gold: "gold",
  success: "success",
  danger: "danger",
  muted: "muted",
  blue: "blue",
  cyan: "blue",
  warning: "gold",
} as const;

/** Premium verdict visualization. Renders only backend-supplied values. */
export function VerdictCard({ run }: { run: Run }): JSX.Element {
  const tone = verdictTone(run.verdict);
  const coverage = run.coverage;
  const completeness = run.trust_signals?.completeness ?? null;
  const conflicts = run.trust_signals?.conflicts ?? null;
  const isCandidate = run.status !== "complete";

  return (
    <Card className="overflow-hidden">
      <div className="grid gap-6 p-6 sm:grid-cols-[1fr_auto] sm:items-center">
        <div>
          <div className="text-[11px] font-medium uppercase tracking-[0.14em] text-faint">
            {isCandidate ? "Working verdict" : "Candidate verdict"}
          </div>
          <div
            className="mt-1 font-serif text-4xl leading-tight tracking-tight sm:text-5xl"
            style={{ color: `rgb(var(--${tone === "muted" ? "muted" : tone}))` }}
          >
            {verdictLabel(run.verdict)}
          </div>
          <div className="mt-3 flex flex-wrap items-center gap-2">
            <Badge tone="muted">
              Confidence band: {bandLabel(run.confidence_band) === "—" ? "not scored yet" : bandLabel(run.confidence_band)}
            </Badge>
            {coverage?.critical_total != null ? (
              <Badge tone={coverage.complete ? "success" : "warning"}>
                Coverage {coverage.critical_met}/{coverage.critical_total}
              </Badge>
            ) : null}
            {conflicts != null ? (
              <Badge tone={conflicts > 0 ? "danger" : "muted"}>
                {conflicts} conflict{conflicts === 1 ? "" : "s"}
              </Badge>
            ) : null}
          </div>
        </div>
        <div className="justify-self-start sm:justify-self-end">
          <ConfidenceRing
            value={completeness}
            tone={RING_TONE[tone]}
            sublabel="completeness"
            size={104}
          />
        </div>
      </div>
      {run.confidence_band == null ? (
        <div className="border-t border-border/40 bg-bg-2/40 px-6 py-2.5 text-[12px] text-faint">
          Confidence bands are computed in a later milestone; today the workspace shows
          deterministic coverage + trust signals from the run.
        </div>
      ) : null}
    </Card>
  );
}
