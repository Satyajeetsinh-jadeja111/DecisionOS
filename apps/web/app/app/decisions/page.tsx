"use client";

import Link from "next/link";

import { DecisionCard } from "../../../components/decision/decision-card";
import { Button } from "../../../components/ui/button";
import { EmptyState, ErrorState, Skeleton } from "../../../components/ui/feedback";
import { api } from "../../../lib/api";
import { useQuery } from "../../../lib/hooks";

export default function DecisionsPage(): JSX.Element {
  const { data, loading, error, reload } = useQuery((s) => api.decisions.list(s), []);
  const decisions = data ?? [];

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-serif text-3xl tracking-tight text-text">Decisions</h1>
          <p className="mt-1 text-[15px] text-muted">Every decision you&apos;re working on.</p>
        </div>
        <Link href="/app/decisions/new">
          <Button variant="primary" icon="plus">
            New Decision
          </Button>
        </Link>
      </div>

      {loading ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[0, 1, 2, 3, 4, 5].map((i) => (
            <Skeleton key={i} className="h-32" />
          ))}
        </div>
      ) : error ? (
        <ErrorState error={error} onRetry={reload} />
      ) : decisions.length === 0 ? (
        <EmptyState
          icon="decisions"
          title="Your first decision starts here."
          description="Create a property decision to begin researching it with DecisionOS."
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
  );
}
