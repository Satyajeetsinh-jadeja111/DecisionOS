"use client";

import { useState } from "react";

import { Icon } from "../../../components/icons";
import { Reveal } from "../../../components/motion/reveal";
import { Badge } from "../../../components/ui/badge";
import { Button } from "../../../components/ui/button";
import { Card, SectionTitle } from "../../../components/ui/card";
import { ErrorState, InlineAlert, Skeleton } from "../../../components/ui/feedback";
import { api } from "../../../lib/api";
import type { PlanInfo } from "../../../lib/api";
import { canWrite, useAuth } from "../../../lib/auth-context";
import { useMutation, useQuery } from "../../../lib/hooks";

function fmt(n: number | null): string {
  if (n == null) return "Unlimited";
  return n.toLocaleString();
}

export default function BillingPage(): JSX.Element {
  const { role } = useAuth();
  const writable = canWrite(role);
  const statusQ = useQuery((s) => api.billing.status(s), []);
  const checkout = useMutation((plan: string) => api.billing.checkout(plan));
  const [notice, setNotice] = useState<string | null>(null);

  const onUpgrade = async (plan: PlanInfo) => {
    const res = await checkout.mutate(plan.key);
    if (res.configured && res.checkout_url) window.location.href = res.checkout_url;
    else setNotice(res.detail);
  };

  const st = statusQ.data;
  const pct = st ? Math.min(st.usage_pct, 100) : 0;
  const nearLimit = pct >= 80;

  return (
    <div className="mx-auto max-w-4xl space-y-8">
      <div>
        <h1 className="font-serif text-3xl tracking-tight text-text">Plan &amp; usage</h1>
        <p className="mt-1 text-[15px] text-muted">Your workspace subscription and token usage.</p>
      </div>

      {statusQ.loading ? (
        <Skeleton className="h-40" />
      ) : statusQ.error ? (
        <ErrorState error={statusQ.error} onRetry={statusQ.reload} />
      ) : st ? (
        <>
          {!st.provider_configured ? (
            <InlineAlert tone="info">
              Billing is running in development mode — no payment provider is configured, so plan
              changes are simulated. Set <code className="font-mono">DECISIONOS_STRIPE_SECRET_KEY</code>{" "}
              to enable real checkout.
            </InlineAlert>
          ) : null}

          {/* Current plan + usage */}
          <Card className="p-6">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <div className="text-[11px] uppercase tracking-[0.16em] text-faint">Current plan</div>
                <div className="mt-1 flex items-center gap-3">
                  <span className="font-serif text-3xl text-text">{st.plan_name}</span>
                  <Badge tone="gold">
                    {st.price_usd_month == null ? "Custom" : `$${st.price_usd_month}/mo`}
                  </Badge>
                </div>
              </div>
              <div className="text-right">
                <div className="tnum font-mono text-2xl text-text">{fmt(st.tokens_used)}</div>
                <div className="text-[12px] text-faint">of {fmt(st.token_limit)} tokens</div>
              </div>
            </div>
            <div className="mt-5">
              <div className="h-2 w-full overflow-hidden rounded-full bg-elevated">
                <div
                  className={`h-full rounded-full transition-[width] duration-700 ${
                    nearLimit ? "bg-warning" : "bg-gold"
                  }`}
                  style={{ width: `${st.token_limit == null ? 6 : pct}%` }}
                />
              </div>
              <div className="mt-2 flex items-center justify-between text-[12px] text-faint">
                <span>{st.token_limit == null ? "Unlimited usage" : `${pct}% used this workspace`}</span>
                {nearLimit && st.token_limit != null ? (
                  <span className="text-warning">Approaching your limit</span>
                ) : null}
              </div>
            </div>
          </Card>

          {notice ? <InlineAlert tone="warning">{notice}</InlineAlert> : null}

          {/* Plans */}
          <div>
            <SectionTitle sub="Upgrade to raise your token quota.">Plans</SectionTitle>
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
              {st.plans.map((p, i) => (
                <Reveal key={p.key} delay={i * 0.05}>
                  <div
                    className={`flex h-full flex-col rounded-lg border p-5 ${
                      p.current ? "border-gold/40 bg-gold/[0.04] shadow-glow" : "border-border/50 bg-surface/60"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-serif text-xl text-text">{p.name}</span>
                      {p.current ? <Badge tone="gold">Current</Badge> : null}
                    </div>
                    <div className="mt-2 tnum font-mono text-2xl text-text">
                      {p.price_usd_month == null ? "Custom" : `$${p.price_usd_month}`}
                      {p.price_usd_month != null && p.price_usd_month > 0 ? (
                        <span className="text-[13px] text-faint">/mo</span>
                      ) : null}
                    </div>
                    <div className="mt-1 text-[12px] text-faint">
                      {fmt(p.token_limit)} tokens{p.token_limit == null ? "" : "/workspace"}
                    </div>
                    <ul className="mt-4 flex-1 space-y-1.5">
                      {p.features.map((f) => (
                        <li key={f} className="flex items-start gap-2 text-[12.5px] text-muted">
                          <Icon name="check" size={13} className="mt-0.5 shrink-0 text-gold" />
                          {f}
                        </li>
                      ))}
                    </ul>
                    <div className="mt-5">
                      {p.current ? (
                        <Button variant="secondary" size="sm" className="w-full" disabled>
                          Your plan
                        </Button>
                      ) : (
                        <Button
                          variant={p.key === "pro" ? "primary" : "secondary"}
                          size="sm"
                          className="w-full"
                          disabled={!writable || checkout.loading}
                          onClick={() => onUpgrade(p)}
                        >
                          {p.price_usd_month == null ? "Contact sales" : `Choose ${p.name}`}
                        </Button>
                      )}
                    </div>
                  </div>
                </Reveal>
              ))}
            </div>
            {!writable ? (
              <p className="mt-3 text-[12px] text-faint">Only an owner can change the plan.</p>
            ) : null}
          </div>
        </>
      ) : null}
    </div>
  );
}
