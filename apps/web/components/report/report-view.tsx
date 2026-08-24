import type { ReportContent, ReportExplanation } from "../../lib/api";
import { verdictLabel, verdictTone } from "../../lib/format";
import { Badge } from "../ui/badge";
import { SourceBadge } from "../ui/badge";

function Section({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}): JSX.Element {
  return (
    <section className="border-t border-border/40 py-6 first:border-t-0">
      <h3 className="mb-3 text-[12px] font-semibold uppercase tracking-[0.14em] text-faint">
        {title}
      </h3>
      {children}
    </section>
  );
}

function List({ items }: { items?: string[] }): JSX.Element {
  if (!items || items.length === 0) {
    return <p className="text-sm text-faint">None recorded.</p>;
  }
  return (
    <ul className="space-y-2">
      {items.map((t, i) => (
        <li key={i} className="flex gap-2.5 text-[14.5px] leading-relaxed text-text/90">
          <span className="mt-2 h-1 w-1 shrink-0 rounded-full bg-gold" />
          {t}
        </li>
      ))}
    </ul>
  );
}

interface EvidenceRow {
  statement?: string;
  source_tier?: string | null;
  checklist_item?: string;
}

/** LLM-authored, citation-validated explanation — with an honest provenance badge.
 * "llm" only when the model produced schema- and citation-valid output; otherwise the
 * deterministic fallback authored it (this is the local/fake-provider default). */
function Reasoning({
  explanation,
  source,
}: {
  explanation: ReportExplanation;
  source?: "llm" | "deterministic";
}): JSX.Element {
  const authored = source === "llm";
  const cites = (ids: string[]): JSX.Element | null =>
    ids.length ? (
      <span className="ml-1 font-mono text-[10.5px] text-faint">
        [{ids.map((id) => id.slice(0, 8)).join(", ")}]
      </span>
    ) : null;

  return (
    <Section title="Reasoning &amp; Explainability">
      <div className="mb-4">
        <Badge tone={authored ? "success" : "muted"}>
          {authored ? "Authored by Gemini (schema + citation validated)" : "Deterministic explanation"}
        </Badge>
        {!authored ? (
          <p className="mt-2 text-[12.5px] leading-relaxed text-faint">
            Generated deterministically from validated evidence (the active provider did not
            return a citation-valid explanation). Every statement below cites real evidence.
          </p>
        ) : null}
      </div>

      {explanation.executive_summary ? (
        <p className="mb-4 text-[14.5px] leading-relaxed text-text/90">
          {explanation.executive_summary}
        </p>
      ) : null}

      {explanation.key_findings.length > 0 ? (
        <ul className="space-y-2">
          {explanation.key_findings.map((f, i) => (
            <li key={i} className="flex gap-2.5 text-[14px] leading-relaxed text-text/90">
              <span className="mt-2 h-1 w-1 shrink-0 rounded-full bg-gold" />
              <span>
                {f.statement}
                {cites(f.evidence_ids)}
              </span>
            </li>
          ))}
        </ul>
      ) : null}

      {explanation.conflicts.length > 0 ? (
        <div className="mt-4">
          <div className="mb-2 text-[11px] font-semibold uppercase tracking-[0.12em] text-danger">
            Conflicting signals
          </div>
          <ul className="space-y-2">
            {explanation.conflicts.map((c, i) => (
              <li key={i} className="flex gap-2.5 text-[14px] leading-relaxed text-text/90">
                <span className="mt-2 h-1 w-1 shrink-0 rounded-full bg-danger" />
                <span>
                  {c.statement}
                  {cites(c.evidence_ids)}
                </span>
              </li>
            ))}
          </ul>
        </div>
      ) : null}
    </Section>
  );
}

/** Editorial, printable intelligence report rendered entirely from backend content. */
export function ReportView({
  content,
  generatedAt,
}: {
  content: ReportContent;
  generatedAt?: string | null;
}): JSX.Element {
  const rec = content.recommendation ?? {};
  const tone = verdictTone(rec.verdict);
  const address =
    (content.subject as { address?: string })?.address ?? content.title ?? "Property";
  const evidence = (content.evidence as EvidenceRow[] | undefined) ?? [];

  return (
    <article className="mx-auto max-w-3xl rounded-lg border border-border/50 bg-surface/60 p-8 shadow-panel sm:p-12">
      <header className="border-b border-border/40 pb-6">
        <div className="text-[11px] font-medium uppercase tracking-[0.18em] text-gold">
          DecisionOS Intelligence Report
        </div>
        <h1 className="mt-2 font-serif text-3xl leading-tight text-text sm:text-4xl">{address}</h1>
        {generatedAt ? (
          <p className="mt-2 text-[13px] text-faint">Generated {generatedAt}</p>
        ) : null}
        <div className="mt-4">
          <span
            className="font-serif text-2xl"
            style={{ color: `rgb(var(--${tone === "muted" ? "muted" : tone}))` }}
          >
            {verdictLabel(rec.verdict)}
          </span>
        </div>
      </header>

      {rec.rationale ? (
        <Section title="Decision Verdict">
          <p className="text-[15px] leading-relaxed text-text/90">{rec.rationale}</p>
        </Section>
      ) : null}

      {content.executive_summary ? (
        <Section title="Executive Summary">
          <p className="text-[15px] leading-relaxed text-text/90">{content.executive_summary}</p>
        </Section>
      ) : null}

      {content.explanation ? (
        <Reasoning explanation={content.explanation} source={content.explanation_source} />
      ) : null}

      <Section title="Key Findings">
        <List items={content.why} />
      </Section>

      {content.risks && content.risks.length > 0 ? (
        <Section title="Risks">
          <List items={content.risks} />
        </Section>
      ) : null}

      <Section title="Evidence">
        {evidence.length === 0 ? (
          <p className="text-sm text-faint">No evidence recorded.</p>
        ) : (
          <ul className="space-y-3">
            {evidence.map((e, i) => (
              <li key={i} className="flex items-start gap-2.5">
                <SourceBadge tier={e.source_tier} />
                <span className="text-[14px] leading-relaxed text-text/90">{e.statement}</span>
              </li>
            ))}
          </ul>
        )}
      </Section>

      {content.assumptions && content.assumptions.length > 0 ? (
        <Section title="Assumptions">
          <List items={content.assumptions} />
        </Section>
      ) : null}

      {content.unknowns && content.unknowns.length > 0 ? (
        <Section title="Unresolved Questions">
          <div className="flex flex-wrap gap-2">
            {content.unknowns.map((u, i) => (
              <Badge key={i} tone="warning">
                {u}
              </Badge>
            ))}
          </div>
        </Section>
      ) : null}

      <Section title="Recommended Next Actions">
        <List items={content.recommended_next_actions} />
      </Section>
    </article>
  );
}
