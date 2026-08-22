import { cn } from "../../lib/cn";

/**
 * Radial ring for a 0..1 ratio (coverage / completeness). Purely a visualization
 * of backend-supplied values — it never invents a number.
 */
export function ConfidenceRing({
  value,
  size = 84,
  label,
  sublabel,
  tone = "gold",
}: {
  value: number | null | undefined;
  size?: number;
  label?: string;
  sublabel?: string;
  tone?: "gold" | "blue" | "success" | "danger" | "muted";
}): JSX.Element {
  const pct = value == null ? null : Math.max(0, Math.min(1, value));
  const stroke = 6;
  const r = (size - stroke) / 2;
  const c = 2 * Math.PI * r;
  const toneVar =
    tone === "blue"
      ? "var(--blue)"
      : tone === "success"
        ? "var(--success)"
        : tone === "danger"
          ? "var(--danger)"
          : tone === "muted"
            ? "var(--faint)"
            : "var(--gold)";
  return (
    <div className="relative inline-grid place-items-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="rgb(var(--border) / 0.3)" strokeWidth={stroke} />
        {pct != null ? (
          <circle
            cx={size / 2}
            cy={size / 2}
            r={r}
            fill="none"
            stroke={`rgb(${toneVar})`}
            strokeWidth={stroke}
            strokeLinecap="round"
            strokeDasharray={c}
            strokeDashoffset={c * (1 - pct)}
            style={{ transition: "stroke-dashoffset 0.8s cubic-bezier(0.16,1,0.3,1)" }}
          />
        ) : null}
      </svg>
      <div className="absolute inset-0 grid place-items-center text-center">
        <div>
          <div className={cn("tnum font-mono text-lg font-medium text-text")}>
            {pct == null ? "—" : label ?? `${Math.round(pct * 100)}%`}
          </div>
          {sublabel ? <div className="text-[10px] uppercase tracking-wide text-faint">{sublabel}</div> : null}
        </div>
      </div>
    </div>
  );
}
