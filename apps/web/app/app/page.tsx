"use client";

import Link from "next/link";

import { DecisionCard } from "../../components/decision/decision-card";
import { Button } from "../../components/ui/button";
import { SectionTitle } from "../../components/ui/card";
import { EmptyState, ErrorState, Skeleton } from "../../components/ui/feedback";
import { MetricCard } from "../../components/ui/metric";
import { api } from "../../lib/api";
import { useAuth } from "../../lib/auth-context";
import { useQuery } from "../../lib/hooks";

function greeting(): string {
  const h = new Date().getHours();
  if (h < 12) return "Good morning";
  if (h < 18) return "Good afternoon";
  return "Good evening";
}

export default function DashboardPage(): JSX.Element {
  const { me } = useAuth();
  const { data, loading, error, reload } = useQuery((s) => api.decisions.list(s), []);
  const decisions = data ?? [];

  const total = decisions.length;
  const running = decisions.filter((d) => d.status === "running").length;
  const ready = decisions.filter((d) => d.status === "ready").length;
  const complete = decisions.filter((d) => d.status === "complete").length;
  const firstName = me?.user.name?.split(" ")[0] ?? "there";

  return (
    <div className="mx-auto max-w-6xl space-y-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-serif text-3xl tracking-tight text-text">
            {greeting()}, {firstName}
          </h1>
          <p className="mt-1 text-[15px] text-muted">Your decision intelligence workspace.</p>
        </div>
        <Link href="/app/decisions/new">
          <Button variant="primary" icon="plus">
            New Decision
          </Button>
        </Link>
      </div>

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <MetricCard label="Total decisions" value={total} icon="decisions" tone="gold" />
        <MetricCard label="Ready to run" value={ready} icon="runs" tone="blue" />
        <MetricCard label="In progress" value={running} icon="activity" tone="cyan" />
        <MetricCard label="Completed" value={complete} icon="shield" tone="success" />
      </div>

      <div>
        <SectionTitle sub="What are you deciding?">Recent decisions</SectionTitle>
        {loading ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {[0, 1, 2].map((i) => (
              <Skeleton key={i} className="h-32" />
            ))}
          </div>
        ) : error ? (
          <ErrorState error={error} onRetry={reload} />
        ) : decisions.length === 0 ? (
          <EmptyState
            icon="decisions"
            title="Your first decision starts here."
            description="Create a property decision and DecisionOS will research it, gather evidence, and produce a transparent verdict."
            action={
              <Link href="/app/decisions/new">
                <Button variant="primary" icon="plus">
                  Create a Decision
                </Button>
              </Link>
            }
          />
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {decisions.map((d) => (
              <DecisionCard key={d.id} decision={d} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
