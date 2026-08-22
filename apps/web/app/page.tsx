"use client";

import Link from "next/link";

import { Wordmark } from "../components/brand";
import { Icon } from "../components/icons";
import type { IconName } from "../components/icons";
import { ThemeToggle } from "../components/theme-toggle";
import { Button } from "../components/ui/button";
import { DecisionCore } from "../components/visualizations/decision-core";
import { useAuth } from "../lib/auth-context";

const STEPS = [
  { n: "1", title: "Frame the question", body: "Define the decision and the subject under review." },
  { n: "2", title: "Gather evidence", body: "Connectors collect attributed, sourced findings." },
  { n: "3", title: "Verify claims", body: "Reasoning links evidence to claims — for and against." },
  { n: "4", title: "Reason transparently", body: "A candidate verdict is gated on real coverage." },
  { n: "5", title: "Produce a decision", body: "A printable, evidence-backed intelligence report." },
];

const FEATURES: { icon: IconName; title: string; body: string }[] = [
  {
    icon: "evidence",
    title: "Evidence Intelligence",
    body: "Every finding is immutable and attributed to a source with a reliability tier, freshness, and licence.",
  },
  {
    icon: "scale",
    title: "Transparent Reasoning",
    body: "Verdicts trace back through claims to evidence to sources. No conclusion appears without its provenance.",
  },
  {
    icon: "shield",
    title: "Confidence & Risk",
    body: "Coverage of the critical checklist gates the verdict — insufficient evidence is stated, never faked.",
  },
  {
    icon: "reports",
    title: "Decision Reports",
    body: "Editorial, printable reports with an executive summary, risks, assumptions, and next actions.",
  },
  {
    icon: "members",
    title: "Multi-tenant Collaboration",
    body: "Organizations, roles, and row-level isolation — your decisions stay yours.",
  },
  {
    icon: "runs",
    title: "Live Research",
    body: "Watch the four-role pipeline work in real time over a streaming connection.",
  },
];

export default function LandingPage(): JSX.Element {
  const { authenticated, loading } = useAuth();
  const primaryHref = authenticated ? "/app" : "/signup";

  return (
    <div className="relative overflow-hidden">
      <div className="pointer-events-none absolute inset-0 grid-bg opacity-40" />
      <header className="relative z-10 mx-auto flex h-20 max-w-6xl items-center justify-between px-6">
        <Wordmark />
        <nav className="flex items-center gap-2">
          <ThemeToggle />
          {loading ? null : authenticated ? (
            <Link href="/app">
              <Button variant="primary" size="sm" iconRight="arrow-right">
                Open workspace
              </Button>
            </Link>
          ) : (
            <>
              <Link href="/login">
                <Button variant="ghost" size="sm">
                  Sign in
                </Button>
              </Link>
              <Link href="/signup">
                <Button variant="primary" size="sm">
                  Start a Decision
                </Button>
              </Link>
            </>
          )}
        </nav>
      </header>

      {/* Hero */}
      <section className="relative z-10 mx-auto grid max-w-6xl items-center gap-10 px-6 pb-24 pt-10 lg:grid-cols-[1.1fr_0.9fr] lg:pt-16">
        <div className="animate-fade-up">
          <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-border/50 bg-surface/50 px-3 py-1 text-[11px] font-medium uppercase tracking-[0.16em] text-gold">
            <Icon name="sparkle" size={13} /> Decision Intelligence Platform
          </div>
          <h1 className="font-serif text-5xl leading-[1.05] tracking-tight text-text sm:text-6xl">
            Make decisions with evidence, not assumptions.
          </h1>
          <p className="mt-5 max-w-xl text-[17px] leading-relaxed text-muted">
            DecisionOS researches complex questions, connects evidence, and turns fragmented
            information into transparent, evidence-backed recommendations.
          </p>
          <div className="mt-8 flex flex-wrap items-center gap-3">
            <Link href={primaryHref}>
              <Button variant="primary" size="lg" iconRight="arrow-right">
                Start a Decision
              </Button>
            </Link>
            <a href="#workflow">
              <Button variant="secondary" size="lg">
                Explore the Platform
              </Button>
            </a>
          </div>
          <p className="mt-4 text-[12px] text-faint">
            First vertical: Property Intelligence — “Should I buy this property?”
          </p>
        </div>
        <div className="relative grid place-items-center">
          <DecisionCore status="running" size={360} className="max-w-full" />
        </div>
      </section>

      {/* Workflow */}
      <section id="workflow" className="relative z-10 border-t border-border/40 bg-bg-2/40">
        <div className="mx-auto max-w-6xl px-6 py-16">
          <h2 className="text-[12px] font-semibold uppercase tracking-[0.16em] text-faint">
            A trusted decision workflow
          </h2>
          <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
            {STEPS.map((s) => (
              <div key={s.n} className="rounded-lg border border-border/50 bg-surface/50 p-5">
                <div className="grid h-8 w-8 place-items-center rounded-md border border-gold/30 bg-gold/10 font-mono text-sm text-gold">
                  {s.n}
                </div>
                <h3 className="mt-3 text-[15px] font-semibold text-text">{s.title}</h3>
                <p className="mt-1 text-[13px] leading-relaxed text-muted">{s.body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="relative z-10 mx-auto max-w-6xl px-6 py-20">
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((f) => (
            <div key={f.title} className="rounded-lg border border-border/50 bg-surface/50 p-6 transition-colors hover:border-gold/25">
              <div className="grid h-11 w-11 place-items-center rounded-lg border border-border/50 bg-elevated text-blue">
                <Icon name={f.icon} size={20} />
              </div>
              <h3 className="mt-4 text-lg font-semibold text-text">{f.title}</h3>
              <p className="mt-1.5 text-[14px] leading-relaxed text-muted">{f.body}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="relative z-10 border-t border-border/40">
        <div className="mx-auto max-w-3xl px-6 py-20 text-center">
          <h2 className="font-serif text-4xl tracking-tight text-text">
            Your next decision, backed by evidence.
          </h2>
          <div className="mt-7 flex justify-center">
            <Link href={primaryHref}>
              <Button variant="primary" size="lg" iconRight="arrow-right">
                Start a Decision
              </Button>
            </Link>
          </div>
        </div>
      </section>

      <footer className="relative z-10 border-t border-border/40">
        <div className="mx-auto flex max-w-6xl flex-col items-center justify-between gap-3 px-6 py-8 text-[13px] text-faint sm:flex-row">
          <Wordmark />
          <p>Decision intelligence for high-stakes decisions.</p>
        </div>
      </footer>
    </div>
  );
}
