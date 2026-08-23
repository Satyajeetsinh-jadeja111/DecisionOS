"use client";

import Link from "next/link";
import { useState } from "react";

import { ClaimCard } from "../../../../components/claim/claim-card";
import { VerdictCard } from "../../../../components/decision/verdict-card";
import { EvidenceCard } from "../../../../components/evidence/evidence-card";
import { Icon } from "../../../../components/icons";
import { ReportView } from "../../../../components/report/report-view";
import { RunProgress } from "../../../../components/run/run-progress";
import { Button } from "../../../../components/ui/button";
import { Card, SectionTitle } from "../../../../components/ui/card";
import { EmptyState, ErrorState, InlineAlert, Skeleton } from "../../../../components/ui/feedback";
import { RunStatusBadge } from "../../../../components/ui/status";
import { Tabs } from "../../../../components/ui/tabs";
import { ApiError, api } from "../../../../lib/api";
import type { Run } from "../../../../lib/api";
import { canWrite, useAuth } from "../../../../lib/auth-context";
import { formatDate } from "../../../../lib/format";
import { useMutation, useQuery } from "../../../../lib/hooks";

const ACTIVE = new Set(["queued", "planning", "researching", "reasoning", "reporting"]);

export default function WorkspacePage({ params }: { params: { id: string } }): JSX.Element {
  const id = params.id;
  const { role } = useAuth();
  const writable = canWrite(role);
  const [tab, setTab] = useState("overview");

  const decisionQ = useQuery((s) => api.decisions.get(id, s), [id]);
  const runsQ = useQuery((s) => api.runs.listForDecision(id, s), [id]);
  const currentRunId = runsQ.data?.[0]?.run_id;

  const run: Run | undefined = runsQ.data?.[0];
  const active = run ? ACTIVE.has(run.status) : false;

  const runDetailQ = useQuery((s) => api.runs.get(currentRunId!, s), [currentRunId], {
    enabled: !!currentRunId,
    refetchInterval: active ? 1600 : undefined,
  });
  const liveRun = runDetailQ.data ?? run;
  const liveActive = liveRun ? ACTIVE.has(liveRun.status) : false;
  const hasData =
    !!currentRunId &&
    !!liveRun &&
    ["researching", "reasoning", "reporting", "complete"].includes(liveRun.status);

  const evidenceQ = useQuery((s) => api.evidence.listForRun(currentRunId!, s), [currentRunId, liveRun?.status], {
    enabled: hasData,
  });
  const claimsQ = useQuery((s) => api.claims.listForRun(currentRunId!, s), [currentRunId, liveRun?.status], {
    enabled: hasData,
  });
  const reportQ = useQuery((s) => api.reports.getForRun(currentRunId!, s), [currentRunId, liveRun?.status], {
    enabled: !!currentRunId && liveRun?.status === "complete",
  });

  const startRun = useMutation(() => api.runs.start(id, "deep", crypto.randomUUID()));
  const cancelRun = useMutation((runId: string) => api.runs.cancel(runId));

  const onStart = async () => {
    try {
      await startRun.mutate();
      setTab("overview");
      runsQ.reload();
    } catch {
      /* surfaced below */
    }
  };
  const onCancel = async () => {
    if (!currentRunId) return;
    await cancelRun.mutate(currentRunId);
    runDetailQ.reload();
  };

  const decision = decisionQ.data;
  const address =
    (decision?.subject as { address?: string } | undefined)?.address ??
    (decision?.inputs as { address?: string } | undefined)?.address ??
    "—";

  if (decisionQ.loading) {
    return (
      <div className="mx-auto max-w-5xl space-y-4">
        <Skeleton className="h-8 w-64" />
        <Skeleton className="h-40" />
      </div>
    );
  }
  if (decisionQ.error || !decision) {
    return (
      <div className="mx-auto max-w-5xl">
        <ErrorState error={decisionQ.error} onRetry={decisionQ.reload} />
      </div>
    );
  }

  const startError =
    startRun.error instanceof ApiError
      ? startRun.error.isForbidden
        ? "You don't have permission to run analyses."
        : (startRun.error.problem.detail ?? "Could not start the run.")
      : startRun.error
        ? "Could not reach DecisionOS."
        : null;

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <div data-print-hide>
        <Link href="/app/decisions" className="inline-flex items-center gap-1.5 text-[13px] text-muted hover:text-text">
          <Icon name="chevron-left" size={15} /> Decisions
        </Link>
        <div className="mt-2 flex flex-wrap items-start justify-between gap-4">
          <div className="min-w-0">
            <h1 className="font-serif text-3xl leading-tight tracking-tight text-text">{decision.title}</h1>
            <div className="mt-1.5 flex items-center gap-2 text-[14px] text-muted">
              <Icon name="map-pin" size={15} className="text-faint" />
              {address}
              {liveRun ? <RunStatusBadge status={liveRun.status} /> : null}
            </div>
          </div>
          <div className="flex items-center gap-2">
            {liveActive ? (
              writable ? (
                <Button variant="secondary" icon="x" onClick={onCancel} loading={cancelRun.loading}>
                  Cancel
                </Button>
              ) : null
            ) : (
              <Button
                variant="primary"
                icon="runs"
                onClick={onStart}
                loading={startRun.loading}
                disabled={!writable}
                title={writable ? undefined : "Viewers cannot run analyses"}
              >
                {liveRun ? "Re-run analysis" : "Run analysis"}
              </Button>
            )}
          </div>
        </div>
      </div>

      {startError ? <InlineAlert tone="danger">{startError}</InlineAlert> : null}

      <div data-print-hide>
        <Tabs
        items={[
          { key: "overview", label: "Overview" },
          { key: "evidence", label: "Evidence", count: evidenceQ.data?.length },
          { key: "claims", label: "Claims", count: claimsQ.data?.length },
          { key: "report", label: "Report" },
        ]}
        value={tab}
        onChange={setTab}
      />
      </div>

      {tab === "overview" ? (
        <div className="space-y-5">
          {!liveRun ? (
            <EmptyState
              icon="sparkle"
              title="Your decision has not been researched yet."
              description="Run the analysis and DecisionOS will gather evidence, verify claims, and produce a transparent verdict."
              action={
                writable ? (
                  <Button variant="primary" icon="runs" onClick={onStart} loading={startRun.loading}>
                    Start Analysis
                  </Button>
                ) : (
                  <span className="text-[13px] text-faint">Ask an owner or member to run the analysis.</span>
                )
              }
            />
          ) : liveActive ? (
            <RunProgress run={liveRun} onComplete={() => runDetailQ.reload()} />
          ) : liveRun.status === "failed" ? (
            <InlineAlert tone="danger">
              This run failed. You can start a new analysis.
            </InlineAlert>
          ) : liveRun.status === "cancelled" ? (
            <InlineAlert tone="warning">This run was cancelled. Start a new analysis when ready.</InlineAlert>
          ) : (
            <>
              <VerdictCard run={liveRun} />
              <div className="flex flex-wrap gap-3">
                <Button variant="secondary" icon="reports" onClick={() => setTab("report")}>
                  View report
                </Button>
                <Button variant="ghost" icon="evidence" onClick={() => setTab("evidence")}>
                  {evidenceQ.data?.length ?? 0} evidence items
                </Button>
              </div>
            </>
          )}
        </div>
      ) : null}

      {tab === "evidence" ? (
        <EvidenceTab loading={evidenceQ.loading} error={evidenceQ.error} data={evidenceQ.data} hasRun={!!liveRun} />
      ) : null}

      {tab === "claims" ? (
        <ClaimsTab loading={claimsQ.loading} error={claimsQ.error} data={claimsQ.data} hasRun={!!liveRun} />
      ) : null}

      {tab === "report" ? (
        <ReportTab
          runId={currentRunId}
          complete={liveRun?.status === "complete"}
          reportQ={reportQ}
          reportRunFinishedAt={liveRun?.finished_at}
          writable={writable}
        />
      ) : null}
    </div>
  );
}

function EvidenceTab({
  loading,
  error,
  data,
  hasRun,
}: {
  loading: boolean;
  error?: Error;
  data?: import("../../../../lib/api").Evidence[];
  hasRun: boolean;
}): JSX.Element {
  if (!hasRun)
    return <EmptyState icon="evidence" title="Evidence will appear here once research begins." />;
  if (loading)
    return (
      <div className="grid gap-4 sm:grid-cols-2">
        {[0, 1, 2, 3].map((i) => (
          <Skeleton key={i} className="h-28" />
        ))}
      </div>
    );
  if (error) return <ErrorState error={error} />;
  if (!data || data.length === 0)
    return <EmptyState icon="evidence" title="No evidence collected yet." />;
  return (
    <div className="grid gap-4 sm:grid-cols-2">
      {data.map((e) => (
        <EvidenceCard key={e.id} evidence={e} />
      ))}
    </div>
  );
}

function ClaimsTab({
  loading,
  error,
  data,
  hasRun,
}: {
  loading: boolean;
  error?: Error;
  data?: import("../../../../lib/api").Claim[];
  hasRun: boolean;
}): JSX.Element {
  if (!hasRun) return <EmptyState icon="scale" title="Claims appear after reasoning over evidence." />;
  if (loading)
    return (
      <div className="space-y-4">
        {[0, 1, 2].map((i) => (
          <Skeleton key={i} className="h-24" />
        ))}
      </div>
    );
  if (error) return <ErrorState error={error} />;
  if (!data || data.length === 0) return <EmptyState icon="scale" title="No claims yet." />;
  return (
    <div className="space-y-4">
      {data.map((c) => (
        <ClaimCard key={c.id} claim={c} />
      ))}
    </div>
  );
}

function ReportTab({
  runId,
  complete,
  reportQ,
  reportRunFinishedAt,
  writable,
}: {
  runId?: string;
  complete: boolean;
  reportQ: ReturnType<typeof useQuery<import("../../../../lib/api").Report>>;
  reportRunFinishedAt?: string | null;
  writable: boolean;
}): JSX.Element {
  const share = useMutation((rid: string) => api.reports.share(rid));
  const [shareUrl, setShareUrl] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const onShare = async () => {
    if (!runId) return;
    const res = await share.mutate(runId);
    setShareUrl(`${window.location.origin}/r/${res.share_token}`);
  };

  if (!complete) {
    return (
      <EmptyState
        icon="reports"
        title="Your intelligence report appears after a completed run."
        description="Run the analysis to generate a transparent, evidence-backed report."
      />
    );
  }
  if (reportQ.loading) return <Skeleton className="h-96" />;
  if (reportQ.error) return <ErrorState error={reportQ.error} onRetry={reportQ.reload} />;
  if (!reportQ.data?.content) return <EmptyState icon="reports" title="Report not available." />;

  return (
    <div className="space-y-4">
      <div data-print-hide className="flex flex-wrap items-center justify-between gap-3">
        <SectionTitle>Intelligence report</SectionTitle>
        <div className="flex items-center gap-2">
          <Button variant="secondary" size="sm" icon="download" onClick={() => window.print()}>
            Print
          </Button>
          {writable ? (
            <Button variant="secondary" size="sm" icon="share" onClick={onShare} loading={share.loading}>
              Share
            </Button>
          ) : null}
        </div>
      </div>
      {shareUrl ? (
        <Card className="flex flex-wrap items-center gap-3 p-3.5">
          <Icon name="external" size={16} className="text-blue" />
          <code className="min-w-0 flex-1 truncate font-mono text-[12.5px] text-muted">{shareUrl}</code>
          <Button
            size="sm"
            variant="subtle"
            icon={copied ? "check" : "share"}
            onClick={() => {
              void navigator.clipboard.writeText(shareUrl);
              setCopied(true);
              setTimeout(() => setCopied(false), 1500);
            }}
          >
            {copied ? "Copied" : "Copy link"}
          </Button>
        </Card>
      ) : null}
      <ReportView content={reportQ.data.content} generatedAt={formatDate(reportRunFinishedAt)} />
      {runId ? (
        <div data-print-hide>
          <OutcomeCard runId={runId} disabled={!writable} />
        </div>
      ) : null}
    </div>
  );
}

function OutcomeCard({ runId, disabled }: { runId: string; disabled: boolean }): JSX.Element {
  const outcomeQ = useQuery((s) => api.outcomes.get(runId, s), [runId], { enabled: true });
  const submit = useMutation(
    (body: { followed: boolean; result?: string; would_repeat?: boolean }) =>
      api.outcomes.submit(runId, body),
  );
  const existing = outcomeQ.error instanceof ApiError && outcomeQ.error.isNotFound ? null : outcomeQ.data;

  return (
    <Card className="p-5">
      <SectionTitle sub="Feed the decision back once you act on it.">Outcome</SectionTitle>
      {existing ? (
        <InlineAlert tone="success">
          Recorded: {existing.followed ? "followed the recommendation" : "did not follow"}
          {existing.result ? ` · ${existing.result}` : ""}.
        </InlineAlert>
      ) : (
        <div className="flex flex-wrap gap-2">
          <Button
            size="sm"
            variant="secondary"
            disabled={disabled || submit.loading}
            onClick={async () => {
              await submit.mutate({ followed: true, result: "followed" });
              outcomeQ.reload();
            }}
          >
            I followed this
          </Button>
          <Button
            size="sm"
            variant="ghost"
            disabled={disabled || submit.loading}
            onClick={async () => {
              await submit.mutate({ followed: false, result: "did not follow" });
              outcomeQ.reload();
            }}
          >
            I did not
          </Button>
        </div>
      )}
    </Card>
  );
}
