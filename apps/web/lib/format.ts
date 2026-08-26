import type { ConfidenceBand, Verdict } from "./api/types";

export function relativeTime(iso: string | null | undefined): string {
  if (!iso) return "—";
  const then = new Date(iso).getTime();
  if (Number.isNaN(then)) return "—";
  const diff = Date.now() - then;
  const s = Math.round(diff / 1000);
  if (s < 60) return "just now";
  const m = Math.round(s / 60);
  if (m < 60) return `${m}m ago`;
  const h = Math.round(m / 60);
  if (h < 24) return `${h}h ago`;
  const d = Math.round(h / 24);
  if (d < 30) return `${d}d ago`;
  return new Date(iso).toLocaleDateString(undefined, { month: "short", day: "numeric" });
}

export function formatDate(iso: string | null | undefined): string {
  if (!iso) return "—";
  return new Date(iso).toLocaleDateString(undefined, {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

const VERDICT_LABELS: Record<string, string> = {
  // Property domain
  buy: "Buy",
  buy_with_caution: "Buy with caution",
  do_not_buy: "Do not buy",
  // Business-location domain
  go: "Go",
  go_with_caution: "Proceed with caution",
  not_advised: "Not advised",
  // Shared
  insufficient_evidence: "Insufficient evidence",
};

export function verdictLabel(v: string | null | undefined): string {
  if (!v) return "Not yet analyzed";
  return VERDICT_LABELS[v] ?? v;
}

export type Tone = "gold" | "blue" | "cyan" | "success" | "warning" | "danger" | "muted";

export function verdictTone(v: string | null | undefined): Tone {
  switch (v) {
    case "buy":
    case "go":
      return "success";
    case "buy_with_caution":
    case "go_with_caution":
      return "gold";
    case "do_not_buy":
    case "not_advised":
      return "danger";
    case "insufficient_evidence":
      return "muted";
    default:
      return "muted";
  }
}

export function bandLabel(b: ConfidenceBand | null | undefined): string {
  if (!b) return "—";
  return b.charAt(0).toUpperCase() + b.slice(1);
}

const CHECKLIST_LABELS: Record<string, string> = {
  ownership_title: "Ownership / Title",
  encumbrances_liens: "Encumbrances / Liens",
  zoning_legal_use: "Zoning / Legal Use",
  hazard_flood: "Hazard / Flood",
  valuation: "Valuation",
  local_context: "Local Context",
  news_legal_events: "News / Legal Events",
  // Business-location domain
  foot_traffic: "Foot / Vehicle Traffic",
  purchasing_power: "Area Purchasing Power",
  competition: "Nearby Competition",
  property_availability: "Available Property",
  operating_costs: "Rent & Operating Costs",
  staffing: "Staffing / Labour",
  regulatory: "Zoning / Licences",
  accessibility: "Access / Parking / Transit",
};

export function checklistLabel(key: string | null | undefined): string {
  if (!key) return "General";
  return CHECKLIST_LABELS[key] ?? key.replace(/_/g, " ");
}

export function tierLabel(tier: string | null | undefined): string {
  switch (tier) {
    case "T1":
      return "Official";
    case "T2":
      return "Trusted";
    case "T3":
      return "Secondary";
    case "T4":
      return "Contextual";
    default:
      return tier ?? "—";
  }
}

export function initials(name: string | null | undefined, email?: string | null): string {
  const base = (name || email || "?").trim();
  const parts = base.split(/\s+/).filter(Boolean);
  if (parts.length >= 2) return (parts[0]![0]! + parts[1]![0]!).toUpperCase();
  return base.slice(0, 2).toUpperCase();
}
