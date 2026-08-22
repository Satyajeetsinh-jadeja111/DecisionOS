"use client";

import { useEffect, useRef, useState } from "react";

import { api } from "../../lib/api";
import type { Run, RunStatus, StreamState } from "../../lib/api";
import type { RunEventData } from "../../lib/api/events";
import { cn } from "../../lib/cn";
import { Badge } from "../ui/badge";
import { Card } from "../ui/card";
import { DecisionCore } from "../visualizations/decision-core";
import type { CoreStatus } from "../visualizations/decision-core";

const STAGES: { key: RunStatus; label: string }[] = [
  { key: "planning", label: "Plan" },
  { key: "researching", label: "Research" },
  { key: "reasoning", label: "Verify + Reason" },
  { key: "reporting", label: "Report" },
];
const ORDER: RunStatus[] = ["queued", "planning", "researching", "reasoning", "reporting", "complete"];

function coreStatus(s: RunStatus): CoreStatus {
  if (s === "complete") return "success";
  if (s === "failed") return "error";
  if (s === "cancelled") return "warning";
  return "running";
}

function line(name: string, data: RunEventData): string | null {
  const payload = (data.payload as RunEventData) ?? data;
  switch (name) {
    case "planning":
      return "Framing the research plan and objectives…";
    case "researching":
      return typeof payload.evidence_count === "number"
        ? `Collected ${payload.evidence_count} evidence items from sources.`
        : "Gathering evidence from connected sources…";
    case "reasoning":
      return payload.verdict_candidate
        ? `Reasoning complete — candidate verdict formed.`
        : "Verifying claims and reasoning over evidence…";
    case "reporting":
      return "Composing the intelligence report…";
    case "complete":
      return "Analysis complete.";
    case "failed":
      return typeof payload.reason === "string" ? `Run failed: ${payload.reason}` : "Run failed.";
    case "cancelled":
      return "Run cancelled.";
    case "stage":
      return typeof payload.stage === "string"
        ? `${payload.stage[0]!.toUpperCase()}${payload.stage.slice(1)}…`
        : null;
    default:
      return null;
  }
}

const STATE_LABEL: Record<StreamState, string> = {
  connecting: "Connecting",
  connected: "Live",
  reconnecting: "Reconnecting",
  closed: "Closed",
};

interface FeedItem {
  id: number;
  text: string;
  terminal: boolean;
}

export function RunProgress({ run, onComplete }: { run: Run; onComplete?: () => void }): JSX.Element {
  const [feed, setFeed] = useState<FeedItem[]>([]);
  const [state, setState] = useState<StreamState>("connecting");
  const counter = useRef(0);
  const active = !["complete", "failed", "cancelled"].includes(run.status);

  useEffect(() => {
    let cleanup: (() => void) | undefined;
    let mounted = true;
    api
      .openRunStream(run.run_id, {
        onState: (s) => mounted && setState(s),
        onEvent: (name, data) => {
          if (!mounted) return;
          const text = line(name, data);
          if (text) {
            const terminal = ["complete", "failed", "cancelled"].includes(name);
            setFeed((f) => [...f, { id: counter.current++, text, terminal }]);
            if (terminal) onComplete?.();
          }
        },
      })
      .then((c) => {
        cleanup = c;
        if (!mounted) c();
      })
      .catch(() => mounted && setState("closed"));
    return () => {
      mounted = false;
      cleanup?.();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [run.run_id]);

  const currentIdx = ORDER.indexOf(run.status);

  return (
    <Card className="overflow-hidden">
      <div className="grid gap-6 p-6 md:grid-cols-[auto_1fr] md:items-center">
        <div className="mx-auto md:mx-0">
          <DecisionCore status={coreStatus(run.status)} size={220} />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h3 className="font-serif text-2xl text-text">
              {active ? "DecisionOS is researching this property" : "Research finished"}
            </h3>
          </div>
          <p className="mt-1 text-sm text-muted">
            Plan → Research → Verify → Reason → Report. Live progress streams over SSE.
          </p>

          {/* stage stepper */}
          <ol className="mt-5 flex flex-wrap gap-2">
            {STAGES.map((stage) => {
              const idx = ORDER.indexOf(stage.key);
              const done = currentIdx > idx || run.status === "complete";
              const now = run.status === stage.key;
              return (
                <li
                  key={stage.key}
                  className={cn(
                    "flex items-center gap-2 rounded-md border px-3 py-1.5 text-[13px]",
                    now
                      ? "border-cyan/40 bg-cyan/10 text-cyan"
                      : done
                        ? "border-success/30 bg-success/5 text-success"
                        : "border-border/50 text-faint",
                  )}
                >
                  <span
                    className={cn(
                      "grid h-4 w-4 place-items-center rounded-full text-[9px]",
                      now ? "bg-cyan/25" : done ? "bg-success/25" : "bg-elevated",
                    )}
                  >
                    {done ? "✓" : idx}
                  </span>
                  {stage.label}
                </li>
              );
            })}
          </ol>

          <div className="mt-4 flex items-center gap-2">
            <Badge tone={state === "connected" ? "cyan" : state === "reconnecting" ? "warning" : "muted"}>
              <span
                className={cn(
                  "mr-0.5 inline-block h-1.5 w-1.5 rounded-full bg-current",
                  state === "connected" && "animate-pulse",
                )}
              />
              {STATE_LABEL[state]}
            </Badge>
          </div>
        </div>
      </div>

      {feed.length > 0 ? (
        <div className="max-h-52 overflow-y-auto border-t border-border/40 bg-bg-2/40 p-4">
          <ul className="space-y-1.5 font-mono text-[12.5px]">
            {feed.map((item) => (
              <li key={item.id} className={cn("flex gap-2", item.terminal ? "text-gold" : "text-muted")}>
                <span className="text-faint">›</span>
                {item.text}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
    </Card>
  );
}
