import type { DecisionStatus, RunStatus } from "../../lib/api";
import type { Tone } from "../../lib/format";
import { Badge } from "./badge";

const RUN_TONE: Record<RunStatus, Tone> = {
  queued: "muted",
  planning: "blue",
  researching: "blue",
  reasoning: "blue",
  reporting: "blue",
  complete: "success",
  failed: "danger",
  cancelled: "muted",
};

const DECISION_TONE: Record<DecisionStatus, Tone> = {
  draft: "muted",
  ready: "blue",
  running: "cyan",
  complete: "success",
  failed: "danger",
};

function cap(s: string): string {
  return s.charAt(0).toUpperCase() + s.slice(1);
}

export function RunStatusBadge({ status }: { status: RunStatus }): JSX.Element {
  const active = ["planning", "researching", "reasoning", "reporting"].includes(status);
  return (
    <Badge tone={RUN_TONE[status]}>
      {active ? (
        <span className="mr-0.5 inline-block h-1.5 w-1.5 animate-pulse rounded-full bg-current" />
      ) : null}
      {cap(status)}
    </Badge>
  );
}

export function DecisionStatusBadge({ status }: { status: DecisionStatus }): JSX.Element {
  return <Badge tone={DECISION_TONE[status]}>{cap(status)}</Badge>;
}
