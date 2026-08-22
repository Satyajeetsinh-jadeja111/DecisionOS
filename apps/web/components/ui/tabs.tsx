"use client";

import { cn } from "../../lib/cn";

export interface TabItem {
  key: string;
  label: string;
  count?: number;
}

export function Tabs({
  items,
  value,
  onChange,
}: {
  items: TabItem[];
  value: string;
  onChange: (key: string) => void;
}): JSX.Element {
  return (
    <div
      role="tablist"
      aria-label="Sections"
      className="flex items-center gap-1 overflow-x-auto rounded-lg border border-border/50 bg-surface/60 p-1"
    >
      {items.map((item) => {
        const active = item.key === value;
        return (
          <button
            key={item.key}
            role="tab"
            aria-selected={active}
            onClick={() => onChange(item.key)}
            className={cn(
              "relative inline-flex items-center gap-2 whitespace-nowrap rounded-md px-3.5 py-1.5 text-[13px] font-medium transition-colors",
              active ? "bg-elevated text-text" : "text-muted hover:text-text",
            )}
          >
            {item.label}
            {typeof item.count === "number" ? (
              <span
                className={cn(
                  "tnum rounded px-1.5 text-[11px]",
                  active ? "bg-gold/15 text-gold" : "bg-elevated text-faint",
                )}
              >
                {item.count}
              </span>
            ) : null}
          </button>
        );
      })}
    </div>
  );
}
