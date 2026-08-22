import Link from "next/link";

import type { Decision } from "../../lib/api";
import { relativeTime, verdictLabel, verdictTone } from "../../lib/format";
import { Badge } from "../ui/badge";
import { Card } from "../ui/card";
import { DecisionStatusBadge } from "../ui/status";
import { Icon } from "../icons";

function addressOf(d: Decision): string {
  const subj = d.subject as { address?: string };
  const inputs = d.inputs as { address?: string };
  return subj.address ?? inputs.address ?? "—";
}

export function DecisionCard({
  decision,
  verdict,
}: {
  decision: Decision;
  verdict?: string | null;
}): JSX.Element {
  return (
    <Card interactive>
      <Link
        href={`/app/decisions/${decision.id}`}
        className="block rounded-lg p-5 focus:outline-none"
      >
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0">
            <h3 className="truncate text-[15px] font-semibold text-text">{decision.title}</h3>
            <div className="mt-1 flex items-center gap-1.5 text-[13px] text-muted">
              <Icon name="map-pin" size={13} className="shrink-0 text-faint" />
              <span className="truncate">{addressOf(decision)}</span>
            </div>
          </div>
          <DecisionStatusBadge status={decision.status} />
        </div>
        <div className="mt-4 flex items-center justify-between border-t border-border/40 pt-3">
          {verdict ? (
            <Badge tone={verdictTone(verdict)}>{verdictLabel(verdict)}</Badge>
          ) : (
            <span className="text-[12px] text-faint">Not analyzed yet</span>
          )}
          <span className="text-[12px] text-faint">{relativeTime(decision.created_at)}</span>
        </div>
      </Link>
    </Card>
  );
}
