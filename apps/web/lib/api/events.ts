import { API_BASE } from "./client";
import { runs } from "./resources";

export type StreamState = "connecting" | "connected" | "reconnecting" | "closed";
export type RunEventData = Record<string, unknown>;

export interface RunStreamHandlers {
  onEvent: (name: string, data: RunEventData) => void;
  onState: (state: StreamState) => void;
}

const NAMED_EVENTS = [
  "stage",
  "planning",
  "researching",
  "reasoning",
  "reporting",
  "complete",
  "failed",
  "cancelled",
] as const;

const TERMINAL = new Set(["complete", "failed", "cancelled"]);

/**
 * Live run progress over SSE. The browser EventSource cannot send an Authorization
 * header, so we first mint a short-lived, single-run stream token (authenticated)
 * and pass it as a query param — the server replays persisted events on connect
 * then streams live ones. EventSource auto-reconnects; we close on a terminal event.
 * Returns a cleanup function.
 */
export async function openRunStream(
  runId: string,
  handlers: RunStreamHandlers,
): Promise<() => void> {
  handlers.onState("connecting");
  const { stream_token } = await runs.streamToken(runId);
  const url = `${API_BASE}/runs/${runId}/events?stream_token=${encodeURIComponent(stream_token)}`;
  const es = new EventSource(url);
  let closed = false;

  const close = () => {
    if (closed) return;
    closed = true;
    es.close();
    handlers.onState("closed");
  };

  const parse = (raw: string): RunEventData => {
    try {
      return JSON.parse(raw) as RunEventData;
    } catch {
      return {};
    }
  };

  es.onopen = () => handlers.onState("connected");
  es.onerror = () => {
    if (!closed) handlers.onState("reconnecting");
  };

  for (const name of NAMED_EVENTS) {
    es.addEventListener(name, (ev) => {
      handlers.onEvent(name, parse((ev as MessageEvent).data));
      if (TERMINAL.has(name)) close();
    });
  }
  es.onmessage = (ev) => handlers.onEvent("message", parse(ev.data));

  return close;
}
