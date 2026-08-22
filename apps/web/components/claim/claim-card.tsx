import type { Claim } from "../../lib/api";
import { checklistLabel } from "../../lib/format";
import { Badge } from "../ui/badge";
import { SourceBadge } from "../ui/badge";
import { Card } from "../ui/card";
import { Icon } from "../icons";

export function ClaimCard({ claim }: { claim: Claim }): JSX.Element {
  const against = claim.stance === "against";
  return (
    <Card className="p-4">
      <div className="flex items-start gap-3">
        <div
          className={
            against
              ? "mt-0.5 grid h-7 w-7 shrink-0 place-items-center rounded-md border border-danger/30 bg-danger/10 text-danger"
              : "mt-0.5 grid h-7 w-7 shrink-0 place-items-center rounded-md border border-success/30 bg-success/10 text-success"
          }
        >
          <Icon name={against ? "alert" : "check"} size={15} />
        </div>
        <div className="min-w-0 flex-1">
          <div className="mb-1.5 flex flex-wrap items-center gap-2">
            <Badge tone={against ? "danger" : "success"}>{against ? "Against" : "For"}</Badge>
            {claim.checklist_item ? (
              <Badge tone="muted">{checklistLabel(claim.checklist_item)}</Badge>
            ) : null}
            <span className="text-[12px] text-faint">
              {claim.evidence.length} evidence item{claim.evidence.length === 1 ? "" : "s"}
            </span>
          </div>
          <p className="text-[14px] leading-relaxed text-text/90">{claim.statement}</p>
          {claim.evidence.length > 0 ? (
            <ul className="mt-3 space-y-2 border-l border-border/40 pl-3">
              {claim.evidence.map((ev) => (
                <li key={ev.id} className="flex items-start gap-2">
                  <SourceBadge tier={ev.source_tier} />
                  <span className="text-[12.5px] leading-relaxed text-muted">{ev.statement}</span>
                </li>
              ))}
            </ul>
          ) : null}
        </div>
      </div>
    </Card>
  );
}
