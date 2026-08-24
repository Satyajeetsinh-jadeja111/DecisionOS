import { apiFetch } from "./client";
import type {
  BillingStatus,
  CheckoutResult,
  Claim,
  Decision,
  DecisionCreate,
  Evidence,
  Invitation,
  Me,
  Outcome,
  Report,
  ReportContent,
  Run,
  RunAccepted,
  ShareResponse,
  StreamToken,
} from "./types";

export const decisions = {
  list: (signal?: AbortSignal) => apiFetch<Decision[]>("/decisions", { signal }),
  get: (id: string, signal?: AbortSignal) => apiFetch<Decision>(`/decisions/${id}`, { signal }),
  create: (payload: DecisionCreate) =>
    apiFetch<Decision>("/decisions", { method: "POST", body: payload }),
  update: (id: string, body: { title: string }) =>
    apiFetch<Decision>(`/decisions/${id}`, { method: "PATCH", body }),
  remove: (id: string) => apiFetch<void>(`/decisions/${id}`, { method: "DELETE" }),
};

export const runs = {
  listForDecision: (decisionId: string, signal?: AbortSignal) =>
    apiFetch<Run[]>(`/decisions/${decisionId}/runs`, { signal }),
  get: (runId: string, signal?: AbortSignal) => apiFetch<Run>(`/runs/${runId}`, { signal }),
  start: (decisionId: string, depth: "shallow" | "deep" = "deep", idempotencyKey?: string) =>
    apiFetch<RunAccepted>(`/decisions/${decisionId}/runs`, {
      method: "POST",
      body: { depth },
      headers: idempotencyKey ? { "Idempotency-Key": idempotencyKey } : undefined,
    }),
  cancel: (runId: string) => apiFetch<Run>(`/runs/${runId}/cancel`, { method: "POST" }),
  streamToken: (runId: string) =>
    apiFetch<StreamToken>(`/runs/${runId}/stream-token`, { method: "POST" }),
};

export const evidence = {
  listForRun: (runId: string, signal?: AbortSignal) =>
    apiFetch<Evidence[]>(`/runs/${runId}/evidence`, { signal }),
};

export const claims = {
  listForRun: (runId: string, signal?: AbortSignal) =>
    apiFetch<Claim[]>(`/runs/${runId}/claims`, { signal }),
};

export interface PublicReport {
  report_id: string;
  content: ReportContent | null;
}

export const reports = {
  getForRun: (runId: string, signal?: AbortSignal) =>
    apiFetch<Report>(`/runs/${runId}/report`, { signal }),
  share: (runId: string, expiresInSeconds?: number) =>
    apiFetch<ShareResponse>(`/runs/${runId}/report/share`, {
      method: "POST",
      body: { expires_in_seconds: expiresInSeconds ?? null },
    }),
  revokeShare: (shareId: string) =>
    apiFetch<void>(`/report-shares/${shareId}`, { method: "DELETE" }),
  public: (token: string, signal?: AbortSignal) =>
    apiFetch<PublicReport>(`/r/${token}`, { anonymous: true, signal }),
};

export const outcomes = {
  get: (runId: string, signal?: AbortSignal) =>
    apiFetch<Outcome>(`/runs/${runId}/outcome`, { signal }),
  submit: (
    runId: string,
    body: { followed?: boolean; result?: string; would_repeat?: boolean; notes?: string },
  ) => apiFetch<Outcome>(`/runs/${runId}/outcome`, { method: "POST", body }),
};

export const org = {
  members: (signal?: AbortSignal) =>
    apiFetch<Array<{ user_id: string; role: string }>>("/org/members", { signal }),
  me: (signal?: AbortSignal) => apiFetch<Me>("/me", { signal }),
  invite: (body: { email: string; role: string }) =>
    apiFetch<Invitation>("/org/invites", { method: "POST", body }),
};

export const billing = {
  status: (signal?: AbortSignal) => apiFetch<BillingStatus>("/billing", { signal }),
  checkout: (plan_key: string) =>
    apiFetch<CheckoutResult>("/billing/checkout", { method: "POST", body: { plan_key } }),
  portal: () => apiFetch<CheckoutResult>("/billing/portal", { method: "POST" }),
};
