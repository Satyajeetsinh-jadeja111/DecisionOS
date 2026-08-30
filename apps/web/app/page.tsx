"use client";

import Link from "next/link";

import { Wordmark } from "../components/brand";
import { Icon } from "../components/icons";
import type { IconName } from "../components/icons";
import { Reveal, RevealLines } from "../components/motion/reveal";
import { ThemeToggle } from "../components/theme-toggle";
import { Button } from "../components/ui/button";
import { DecisionCore } from "../components/visualizations/decision-core";
import { useAuth } from "../lib/auth-context";

const LIFECYCLE = [
  { n: "01", t: "Frame the question", d: "Define the decision and the subject under review." },
  { n: "02", t: "Gather evidence", d: "Connectors retrieve attributed, sourced findings." },
  { n: "03", t: "Verify claims", d: "Reasoning links evidence to claims — for and against." },
  { n: "04", t: "Reason transparently", d: "A verdict is gated on real coverage — never guessed." },
  { n: "05", t: "Produce a decision", d: "An editorial, evidence-backed intelligence report." },
];

const EPISTEMICS: { label: string; tone: string; d: string }[] = [
  { label: "Fact", tone: "text-gold", d: "Authoritative, high-certainty evidence from a tier-one source." },
  { label: "Inference", tone: "text-blue", d: "Reasoned from evidence, with its certainty made explicit." },
  { label: "Unknown", tone: "text-warning", d: "A critical question the evidence does not yet answer." },
  { label: "Conflict", tone: "text-danger", d: "Contradicting evidence, surfaced — never quietly averaged away." },
];

const BANDS = [
  { b: "High", d: "Complete coverage, authoritative sources, no conflicts." },
  { b: "Medium", d: "Strong coverage with minor gaps or a single conflict." },
  { b: "Low", d: "Covered, but weak sources or contradictions remain." },
  { b: "Insufficient", d: "A critical item is uncovered — no verdict is asserted." },
];

const SECURITY: { icon: IconName; t: string; d: string }[] = [
  { icon: "shield", t: "Row-level isolation", d: "Every record is tenant-scoped at the database, enforced by a non-privileged role." },
  { icon: "scale", t: "Evidence-gated verdicts", d: "No conclusion appears without provenance; missing evidence is stated, not faked." },
  { icon: "evidence", t: "Untrusted content is data", d: "Fetched content is wrapped and validated — it can never become an instruction." },
];

function Eyebrow({ children }: { children: React.ReactNode }): JSX.Element {
  return (
    <div className="mb-5 inline-flex items-center gap-2.5 text-[11px] font-medium uppercase tracking-[0.22em] text-gold/90">
      <span className="h-px w-6 bg-gold/40" />
      {children}
    </div>
  );
}

export default function LandingPage(): JSX.Element {
  const { authenticated, loading } = useAuth();
  const primaryHref = authenticated ? "/app" : "/signup";

  return (
    <div className="relative">
      {/* Nav */}
      <header className="sticky top-0 z-30 border-b border-border/60 bg-bg/70 backdrop-blur-xl">
        <div className="mx-auto flex h-[68px] max-w-[1200px] items-center justify-between px-6">
          <Wordmark />
          <nav className="hidden items-center gap-8 text-[13.5px] text-muted md:flex">
            <a href="#how" className="transition-colors hover:text-text">How it works</a>
            <a href="#trust" className="transition-colors hover:text-text">Trust</a>
            <a href="#security" className="transition-colors hover:text-text">Security</a>
          </nav>
          <div className="flex items-center gap-2">
            <ThemeToggle />
            {loading ? null : authenticated ? (
              <Link href="/app"><Button variant="primary" size="sm" iconRight="arrow-right">Workspace</Button></Link>
            ) : (
              <>
                <Link href="/login"><Button variant="ghost" size="sm">Sign in</Button></Link>
                <Link href="/signup"><Button variant="primary" size="sm">Start a decision</Button></Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="mx-auto grid max-w-[1200px] items-center gap-8 px-6 pb-28 pt-16 lg:grid-cols-[1.05fr_0.95fr] lg:pt-24">
        <div>
          <Eyebrow>Decision Intelligence</Eyebrow>
          <h1 className="font-serif text-[clamp(2.6rem,6.4vw,5rem)] font-semibold leading-[0.95] tracking-[-0.035em] text-text">
            <RevealLines lines={["Know why", "you should decide."]} />
          </h1>
          <Reveal delay={0.35}>
            <p className="mt-7 max-w-md text-[17px] leading-relaxed text-muted">
              DecisionOS turns fragmented evidence into traceable, explainable decisions — with a
              verdict that is earned by what the evidence supports, and nothing more.
            </p>
          </Reveal>
          <Reveal delay={0.45}>
            <div className="mt-9 flex flex-wrap items-center gap-3">
              <Link href={primaryHref}><Button variant="primary" size="lg" iconRight="arrow-right">Start a decision</Button></Link>
              <a href="#how"><Button variant="ghost" size="lg">Explore how it works</Button></a>
            </div>
          </Reveal>
          <Reveal delay={0.6}>
            <div className="mt-12 flex flex-wrap items-center gap-x-5 gap-y-2 text-[12px] text-faint">
              <span>Property Intelligence</span>
              <span className="h-3 w-px bg-border/50" />
              <span>Business Location</span>
              <span className="h-3 w-px bg-border/50" />
              <span>Evidence-backed</span>
              <span className="h-3 w-px bg-border/50" />
              <span>Fully explainable</span>
            </div>
          </Reveal>
        </div>
        <div className="relative flex justify-center lg:justify-end">
          <div className="pointer-events-none absolute -inset-12 rounded-full bg-[radial-gradient(circle_at_50%_42%,rgb(var(--gold)/0.12),transparent_60%)] blur-2xl" />
          <div className="pointer-events-none absolute -inset-6 rounded-full bg-[radial-gradient(circle_at_62%_64%,rgb(var(--blue)/0.07),transparent_55%)] blur-2xl" />
          <DecisionCore status="running" size={440} className="max-w-full" />
        </div>
      </section>

      {/* Trust statement */}
      <section className="border-y border-border/50 bg-bg-2/40">
        <div className="mx-auto max-w-[1200px] px-6 py-20">
          <Reveal>
            <p className="max-w-3xl font-serif text-[clamp(1.6rem,3.4vw,2.6rem)] font-normal leading-[1.2] text-text">
              A decision you can defend is a decision you can <span className="text-gold">trace</span> —
              from the recommendation, back through every claim, to the evidence and its source.
            </p>
          </Reveal>
          <div className="mt-14 grid gap-px overflow-hidden rounded-lg border border-border/50 bg-border/40 sm:grid-cols-3">
            {[
              { t: "Evidence, connected", d: "Immutable, attributed findings with a reliability tier, freshness, and licence." },
              { t: "Reasoning, transparent", d: "Claims for and against, each linked to the evidence that produced it." },
              { t: "Confidence, earned", d: "A deterministic band computed from coverage — never chosen by a model." },
            ].map((c, i) => (
              <Reveal key={c.t} delay={i * 0.08} className="bg-surface/70 p-7">
                <h3 className="text-[15px] font-semibold text-text">{c.t}</h3>
                <p className="mt-2 text-[13.5px] leading-relaxed text-muted">{c.d}</p>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* How it works — decision lifecycle */}
      <section id="how" className="mx-auto max-w-[1200px] px-6 py-24">
        <Reveal><Eyebrow>The lifecycle</Eyebrow></Reveal>
        <Reveal delay={0.05}>
          <h2 className="max-w-2xl font-serif text-[clamp(2rem,4vw,3rem)] leading-[1.08] text-text">
            Five deliberate steps, from question to conviction.
          </h2>
        </Reveal>
        <div className="mt-14 space-y-px overflow-hidden rounded-lg border border-border/50 bg-border/40">
          {LIFECYCLE.map((s, i) => (
            <Reveal key={s.n} delay={i * 0.05}>
              <div className="grid grid-cols-[auto_1fr] items-baseline gap-6 bg-surface/60 px-7 py-6 transition-colors hover:bg-elevated/60 sm:grid-cols-[auto_20rem_1fr]">
                <span className="font-mono text-sm text-gold/70">{s.n}</span>
                <h3 className="font-serif text-xl text-text">{s.t}</h3>
                <p className="text-[14px] leading-relaxed text-muted">{s.d}</p>
              </div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* Evidence + Explainability */}
      <section className="border-y border-border/50 bg-bg-2/40">
        <div className="mx-auto grid max-w-[1200px] gap-14 px-6 py-24 lg:grid-cols-2 lg:items-center">
          <div>
            <Reveal><Eyebrow>Explainability</Eyebrow></Reveal>
            <Reveal delay={0.05}>
              <h2 className="font-serif text-[clamp(2rem,4vw,3rem)] leading-[1.08] text-text">
                Every statement, labelled by what it is.
              </h2>
            </Reveal>
            <Reveal delay={0.1}>
              <p className="mt-5 max-w-md text-[15px] leading-relaxed text-muted">
                DecisionOS never blurs certainty. Each piece of evidence is classified, contradictions
                are separated, and unanswered questions are named.
              </p>
            </Reveal>
          </div>
          <div className="grid gap-px overflow-hidden rounded-lg border border-border/50 bg-border/40 sm:grid-cols-2">
            {EPISTEMICS.map((e, i) => (
              <Reveal key={e.label} delay={i * 0.07} className="bg-surface/70 p-6">
                <div className={`font-mono text-[12px] uppercase tracking-[0.16em] ${e.tone}`}>{e.label}</div>
                <p className="mt-2 text-[13.5px] leading-relaxed text-muted">{e.d}</p>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* Trust / confidence */}
      <section id="trust" className="mx-auto max-w-[1200px] px-6 py-24">
        <Reveal><Eyebrow>Confidence</Eyebrow></Reveal>
        <Reveal delay={0.05}>
          <h2 className="max-w-2xl font-serif text-[clamp(2rem,4vw,3rem)] leading-[1.08] text-text">
            A band you can trust, because it is computed — not claimed.
          </h2>
        </Reveal>
        <div className="mt-12 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {BANDS.map((x, i) => (
            <Reveal key={x.b} delay={i * 0.06}>
              <div className="h-full rounded-lg border border-border/50 bg-surface/60 p-6">
                <div className="flex items-center gap-2">
                  <span className="h-2 w-2 rounded-full bg-gold" />
                  <span className="font-serif text-xl text-text">{x.b}</span>
                </div>
                <p className="mt-3 text-[13px] leading-relaxed text-muted">{x.d}</p>
              </div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* Example property decision (illustrative) */}
      <section className="border-y border-border/50 bg-bg-2/40">
        <div className="mx-auto max-w-[1200px] px-6 py-24">
          <Reveal><Eyebrow>An example</Eyebrow></Reveal>
          <Reveal delay={0.05}>
            <div className="overflow-hidden rounded-xl border border-border/60 bg-surface/70 shadow-panel">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border/50 px-7 py-5">
                <div>
                  <div className="text-[11px] uppercase tracking-[0.16em] text-faint">Illustrative example</div>
                  <h3 className="mt-1 font-serif text-2xl text-text">Should I buy 12 Oak Street?</h3>
                </div>
                <span className="rounded-md border border-gold/25 bg-gold/10 px-3 py-1 font-serif text-lg text-gold">
                  Buy with caution
                </span>
              </div>
              <div className="grid gap-px bg-border/40 sm:grid-cols-3">
                {[
                  ["Coverage", "5 / 5 critical items"],
                  ["Confidence band", "Medium — computed by rubric"],
                  ["Contradictions", "1 — moderate flood risk"],
                ].map(([k, v]) => (
                  <div key={k} className="bg-surface/70 px-7 py-5">
                    <div className="text-[12px] text-faint">{k}</div>
                    <div className="mt-1 text-[15px] text-text">{v}</div>
                  </div>
                ))}
              </div>
            </div>
          </Reveal>
        </div>
      </section>

      {/* Security */}
      <section id="security" className="mx-auto max-w-[1200px] px-6 py-24">
        <Reveal><Eyebrow>Security by construction</Eyebrow></Reveal>
        <Reveal delay={0.05}>
          <h2 className="max-w-2xl font-serif text-[clamp(2rem,4vw,3rem)] leading-[1.08] text-text">
            Trust is a property of the system, not a promise.
          </h2>
        </Reveal>
        <div className="mt-12 grid gap-5 md:grid-cols-3">
          {SECURITY.map((s, i) => (
            <Reveal key={s.t} delay={i * 0.07}>
              <div className="h-full rounded-lg border border-border/50 bg-surface/60 p-7">
                <span className="grid h-10 w-10 place-items-center rounded-lg border border-gold/20 bg-gold/8 text-gold">
                  <Icon name={s.icon} size={18} />
                </span>
                <h3 className="mt-4 text-[15px] font-semibold text-text">{s.t}</h3>
                <p className="mt-2 text-[13.5px] leading-relaxed text-muted">{s.d}</p>
              </div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="border-t border-border/50">
        <div className="mx-auto max-w-[900px] px-6 py-28 text-center">
          <Reveal>
            <h2 className="font-serif text-[clamp(2.2rem,5vw,3.6rem)] leading-[1.05] text-text">
              Your next decision, backed by evidence.
            </h2>
          </Reveal>
          <Reveal delay={0.1}>
            <div className="mt-9 flex justify-center">
              <Link href={primaryHref}><Button variant="primary" size="lg" iconRight="arrow-right">Start a decision</Button></Link>
            </div>
          </Reveal>
        </div>
      </section>

      <footer className="border-t border-border/50">
        <div className="mx-auto flex max-w-[1200px] flex-col items-center justify-between gap-3 px-6 py-9 text-[13px] text-faint sm:flex-row">
          <Wordmark />
          <p>Decision intelligence for high-stakes decisions.</p>
        </div>
      </footer>
    </div>
  );
}
