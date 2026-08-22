"use client";

import Link from "next/link";

import { Wordmark } from "../../../components/brand";
import { ReportView } from "../../../components/report/report-view";
import { ThemeToggle } from "../../../components/theme-toggle";
import { EmptyState, ErrorState, Skeleton } from "../../../components/ui/feedback";
import { api } from "../../../lib/api";
import { useQuery } from "../../../lib/hooks";

export default function SharedReportPage({ params }: { params: { token: string } }): JSX.Element {
  const { data, loading, error } = useQuery((s) => api.reports.public(params.token, s), [params.token]);

  return (
    <div className="min-h-screen">
      <header className="mx-auto flex h-16 max-w-3xl items-center justify-between px-6">
        <Link href="/">
          <Wordmark />
        </Link>
        <ThemeToggle />
      </header>
      <main className="mx-auto max-w-3xl px-6 py-8">
        {loading ? (
          <Skeleton className="h-96" />
        ) : error ? (
          <ErrorState error={error} />
        ) : !data?.content ? (
          <EmptyState
            icon="reports"
            title="This shared report is unavailable."
            description="The link may have been revoked or has expired."
          />
        ) : (
          <>
            <div className="mb-4 rounded-md border border-border/40 bg-surface/50 px-4 py-2.5 text-[12px] text-faint">
              You are viewing a shared, read-only DecisionOS intelligence report.
            </div>
            <ReportView content={data.content} />
          </>
        )}
      </main>
    </div>
  );
}
