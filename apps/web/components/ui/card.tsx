import type { ReactNode } from "react";

import { cn } from "../../lib/cn";

export function Card({
  children,
  className,
  interactive,
}: {
  children: ReactNode;
  className?: string;
  interactive?: boolean;
}): JSX.Element {
  return (
    <div
      className={cn(
        // Solid, clean elevation for the light corporate theme; a faint slate border
        // (global default alpha) + soft shadow does the work — no glassy translucency.
        "rounded-lg border bg-surface shadow-panel",
        interactive &&
          "transition-all duration-200 hover:-translate-y-0.5 hover:border-gold/40 hover:shadow-glow focus-within:border-gold/40",
        className,
      )}
    >
      {children}
    </div>
  );
}

export function SectionTitle({
  children,
  sub,
  action,
}: {
  children: ReactNode;
  sub?: ReactNode;
  action?: ReactNode;
}): JSX.Element {
  return (
    <div className="mb-4 flex items-end justify-between gap-4">
      <div>
        <h2 className="text-lg font-semibold tracking-tight text-text">{children}</h2>
        {sub ? <p className="mt-0.5 text-[13px] text-muted">{sub}</p> : null}
      </div>
      {action}
    </div>
  );
}

export function Kbd({ children }: { children: ReactNode }): JSX.Element {
  return (
    <kbd className="rounded border border-border/60 bg-elevated px-1.5 py-0.5 font-mono text-[11px] text-muted">
      {children}
    </kbd>
  );
}
