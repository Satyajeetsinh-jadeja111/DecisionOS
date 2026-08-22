import Link from "next/link";
import type { ReactNode } from "react";

import { Wordmark } from "../brand";
import { DecisionCore } from "../visualizations/decision-core";

/** Split auth layout: form on the left, calm Decision Core on the right. */
export function AuthFrame({
  title,
  subtitle,
  children,
  footer,
}: {
  title: string;
  subtitle: string;
  children: ReactNode;
  footer: ReactNode;
}): JSX.Element {
  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <div className="relative flex flex-col justify-center px-6 py-10 sm:px-12">
        <div className="pointer-events-none absolute inset-0 grid-bg opacity-30" />
        <div className="relative z-10 mx-auto w-full max-w-sm">
          <Link href="/" className="inline-block">
            <Wordmark />
          </Link>
          <h1 className="mt-10 font-serif text-4xl tracking-tight text-text">{title}</h1>
          <p className="mt-2 text-[15px] text-muted">{subtitle}</p>
          <div className="mt-8">{children}</div>
          <div className="mt-6 text-[13px] text-muted">{footer}</div>
        </div>
      </div>
      <div className="relative hidden items-center justify-center overflow-hidden border-l border-border/40 bg-bg-2/50 lg:flex">
        <div
          className="pointer-events-none absolute inset-0"
          style={{
            background:
              "radial-gradient(600px 400px at 50% 40%, rgb(var(--gold) / 0.08), transparent 60%)",
          }}
        />
        <div className="relative z-10 text-center">
          <DecisionCore status="idle" size={340} />
          <p className="mx-auto mt-6 max-w-xs font-serif text-xl text-muted">
            Evidence, connected. Reasoning, transparent.
          </p>
        </div>
      </div>
    </div>
  );
}
