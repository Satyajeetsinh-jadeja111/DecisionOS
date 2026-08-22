import type { Evidence } from "../../lib/api";
import { checklistLabel } from "../../lib/format";
import { Badge } from "../ui/badge";
import { Card } from "../ui/card";
import { SourceBadge } from "../ui/badge";

function itemOf(e: Evidence): string | null {
  const v = e.value as { _checklist_item?: string } | null;
  return v?._checklist_item ?? null;
}

const CERTAINTY_TONE = { high: "success", medium: "gold", low: "muted" } as const;

export function EvidenceCard({ evidence }: { evidence: Evidence }): JSX.Element {
  const item = itemOf(evidence);
  const certainty = evidence.extraction_certainty as keyof typeof CERTAINTY_TONE | null;
  return (
    <Card className="p-4">
      <div className="mb-2.5 flex flex-wrap items-center gap-2">
        <SourceBadge tier={evidence.source_tier} />
        {item ? <Badge tone="muted">{checklistLabel(item)}</Badge> : null}
        {certainty ? (
          <Badge tone={CERTAINTY_TONE[certainty] ?? "muted"}>{certainty} certainty</Badge>
        ) : null}
        {evidence.freshness ? <Badge tone="muted">{evidence.freshness}</Badge> : null}
      </div>
      <p className="text-[14px] leading-relaxed text-text/90">{evidence.statement}</p>
      {evidence.license ? (
        <div className="mt-2.5 border-t border-border/40 pt-2 text-[11px] text-faint">
          Licence: {evidence.license}
        </div>
      ) : null}
    </Card>
  );
}
