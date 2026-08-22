"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";
import type { ReactNode } from "react";

import { useAuth } from "../../lib/auth-context";
import { DecisionCore } from "../visualizations/decision-core";

/** Client-side gate. The backend remains the true authority for every request. */
export function AuthGuard({ children }: { children: ReactNode }): JSX.Element {
  const { authenticated, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !authenticated) {
      const next = typeof window !== "undefined" ? window.location.pathname : "/app";
      router.replace(`/login?next=${encodeURIComponent(next)}`);
    }
  }, [loading, authenticated, router]);

  if (loading || !authenticated) {
    return (
      <div className="grid min-h-screen place-items-center">
        <div className="flex flex-col items-center gap-4 text-muted">
          <DecisionCore status="running" size={160} />
          <p className="text-sm">Preparing your workspace…</p>
        </div>
      </div>
    );
  }
  return <>{children}</>;
}
