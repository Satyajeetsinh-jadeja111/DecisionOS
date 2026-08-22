"use client";

import { useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { api } from "../../lib/api";
import type { Decision } from "../../lib/api";
import { Icon } from "../icons";
import type { IconName } from "../icons";

interface Command {
  id: string;
  label: string;
  icon: IconName;
  hint?: string;
  run: () => void;
}

export function CommandPalette({
  open,
  onClose,
}: {
  open: boolean;
  onClose: () => void;
}): JSX.Element | null {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [decisions, setDecisions] = useState<Decision[]>([]);

  useEffect(() => {
    if (!open) {
      setQuery("");
      return;
    }
    const ctrl = new AbortController();
    api.decisions
      .list(ctrl.signal)
      .then(setDecisions)
      .catch(() => undefined);
    return () => ctrl.abort();
  }, [open]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    if (open) window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  const commands = useMemo<Command[]>(() => {
    const go = (href: string) => () => {
      onClose();
      router.push(href);
    };
    const actions: Command[] = [
      { id: "new", label: "Create a decision", icon: "plus", hint: "Action", run: go("/app/decisions/new") },
      { id: "overview", label: "Go to Overview", icon: "overview", run: go("/app") },
      { id: "decisions", label: "Go to Decisions", icon: "decisions", run: go("/app/decisions") },
      { id: "settings", label: "Open Settings", icon: "settings", run: go("/app/settings") },
    ];
    const q = query.trim().toLowerCase();
    const decisionCmds: Command[] = decisions
      .filter((d) => !q || d.title.toLowerCase().includes(q))
      .slice(0, 6)
      .map((d) => ({
        id: d.id,
        label: d.title,
        icon: "decisions" as IconName,
        hint: "Decision",
        run: go(`/app/decisions/${d.id}`),
      }));
    const filteredActions = q ? actions.filter((a) => a.label.toLowerCase().includes(q)) : actions;
    return [...filteredActions, ...decisionCmds];
  }, [query, decisions, router, onClose]);

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center px-4 pt-[12vh]">
      <div className="absolute inset-0 bg-black/60 backdrop-blur-sm animate-fade-in" onClick={onClose} />
      <div className="relative w-full max-w-xl overflow-hidden rounded-xl border border-border/60 bg-surface shadow-panel animate-fade-up">
        <div className="flex items-center gap-3 border-b border-border/40 px-4">
          <Icon name="search" size={18} className="text-faint" />
          {/* eslint-disable-next-line jsx-a11y/no-autofocus */}
          <input
            autoFocus
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search decisions or run a command…"
            className="h-12 flex-1 bg-transparent text-sm text-text placeholder:text-faint focus:outline-none"
            onKeyDown={(e) => {
              if (e.key === "Enter" && commands[0]) commands[0].run();
            }}
          />
          <kbd className="rounded border border-border/60 bg-elevated px-1.5 py-0.5 font-mono text-[10px] text-faint">
            esc
          </kbd>
        </div>
        <ul className="max-h-80 overflow-y-auto p-2">
          {commands.length === 0 ? (
            <li className="px-3 py-6 text-center text-[13px] text-faint">No matches.</li>
          ) : (
            commands.map((c) => (
              <li key={c.id}>
                <button
                  onClick={c.run}
                  className="flex w-full items-center gap-3 rounded-md px-3 py-2.5 text-left text-[13.5px] text-muted transition-colors hover:bg-elevated hover:text-text"
                >
                  <Icon name={c.icon} size={16} className="text-faint" />
                  <span className="flex-1 truncate">{c.label}</span>
                  {c.hint ? <span className="text-[11px] text-faint">{c.hint}</span> : null}
                </button>
              </li>
            ))
          )}
        </ul>
      </div>
    </div>
  );
}
