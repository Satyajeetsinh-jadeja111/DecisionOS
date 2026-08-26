/** Types mirror the DecisionOS FastAPI response schemas (app/schemas/*). */

export type Role = "owner" | "member" | "viewer";
export type DecisionStatus = "draft" | "ready" | "running" | "complete" | "failed";
export type RunStatus =
  | "queued"
  | "planning"
  | "researching"
  | "reasoning"
  | "reporting"
  | "complete"
  | "failed"
  | "cancelled";
export type Verdict = "buy" | "buy_with_caution" | "do_not_buy" | "insufficient_evidence";
export type ConfidenceBand = "high" | "medium" | "low" | "insufficient";

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface User {
  id: string;
  email: string;
  name: string;
}

export interface Org {
  id: string;
  name: string;
  plan: string;
}

export interface Me {
  user: User;
  org: Org;
  role: Role;
}

export interface Decision {
  id: string;
  domain_key: string;
  title: string;
  inputs: Record<string, unknown>;
  subject: Record<string, unknown>;
  status: DecisionStatus;
  created_at: string;
}

export interface Coverage {
  critical_total?: number;
  critical_met?: number;
  met_items?: string[];
  missing_items?: string[];
  complete?: boolean;
}

export interface TrustSignals {
  completeness?: number;
  corroboration?: string;
  conflicts?: number;
}

export interface Run {
  run_id: string;
  decision_id: string;
  status: RunStatus;
  stage: string | null;
  verdict: Verdict | null;
  confidence_band: ConfidenceBand | null;
  trust_signals: TrustSignals | null;
  coverage: Coverage | null;
  tokens: number | null;
  cost_usd: string | number | null;
  report_id: string | null;
  created_at: string;
  finished_at: string | null;
}

export interface RunAccepted {
  run_id: string;
  status: RunStatus;
  stream_url: string;
}

export interface Evidence {
  id: string;
  statement: string;
  value: Record<string, unknown> | null;
  source_tier: string | null;
  freshness: string | null;
  license: string | null;
  extraction_certainty: string | null;
  source_id: string | null;
}

export interface ClaimEvidenceRef {
  id: string;
  statement: string;
  source_tier: string | null;
  license: string | null;
}

export interface Claim {
  id: string;
  statement: string;
  checklist_item: string | null;
  stance: "for" | "against" | null;
  evidence: ClaimEvidenceRef[];
}

export interface ReportContent {
  subject?: Record<string, unknown>;
  title?: string;
  recommendation?: { verdict?: string; rationale?: string };
  executive_summary?: string;
  why?: string[];
  why_not?: string[];
  evidence?: Array<Record<string, unknown>>;
  conflicting_evidence?: Array<Record<string, unknown>>;
  assumptions?: string[];
  unknowns?: string[];
  risks?: string[];
  recommended_next_actions?: string[];
  coverage?: Coverage;
  explanation?: ReportExplanation | null;
  explanation_source?: "llm" | "deterministic";
  [k: string]: unknown;
}

export interface ExplanationCitation {
  statement: string;
  evidence_ids: string[];
}

export interface ReportExplanation {
  executive_summary: string;
  key_findings: ExplanationCitation[];
  unknowns: string[];
  conflicts: ExplanationCitation[];
  recommendations: string[];
}

export interface Report {
  id: string;
  run_id: string;
  version: number;
  content: ReportContent | null;
}

export interface RunEvent {
  id: string;
  stage: string | null;
  level: string | null;
  payload: Record<string, unknown> | null;
  created_at: string;
}

export interface Outcome {
  id: string;
  run_id: string;
  followed: boolean | null;
  result: string | null;
  would_repeat: boolean | null;
  notes: string | null;
}

export interface ShareResponse {
  share_id: string;
  share_token: string;
  share_url: string;
  expires_at: string | null;
}

export interface StreamToken {
  stream_token: string;
  expires_in_seconds: number;
}

export interface DecisionCreate {
  domain_key?: string;
  title: string;
  inputs: Record<string, unknown>;
}

export interface PlanInfo {
  key: string;
  name: string;
  price_usd_month: number | null;
  token_limit: number | null;
  features: string[];
  current: boolean;
}

export interface BillingStatus {
  plan_key: string;
  plan_name: string;
  price_usd_month: number | null;
  token_limit: number | null;
  tokens_used: number;
  usage_pct: number;
  provider: string;
  provider_configured: boolean;
  plans: PlanInfo[];
}

export interface CheckoutResult {
  configured: boolean;
  checkout_url: string | null;
  detail: string;
}

export interface Invitation {
  id: string;
  email: string;
  role: string;
  token: string;
}
