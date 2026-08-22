import { cn } from "../../lib/cn";
import type { Tone } from "../../lib/format";
import { tierLabel } from "../../lib/format";
import { Icon } from "../icons";
import type { IconName } from "../icons";

export const TONE_CLASSES: Record<Tone, string> = {
  gold: "bg-gold/12 text-gold border-gold/25",
  blue: "bg-blue/12 text-blue border-blue/25",
  cyan: "bg-cyan/12 text-cyan border-cyan/25",
  success: "bg-success/12 text-success border-success/25",
  warning: "bg-warning/12 text-warning border-warning/25",
  danger: "bg-danger/12 text-danger border-danger/25",
  muted: "bg-elevated text-muted border-border/50",
};

export function Badge({
  children,
  tone = "muted",
  icon,
  className,
}: {
  children: React.ReactNode;
  tone?: Tone;
  icon?: IconName;
  className?: string;
}): JSX.Element {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-md border px-2 py-0.5 text-[12px] font-medium",
        TONE_CLASSES[tone],
        className,
      )}
    >
      {icon ? <Icon name={icon} size={12} /> : null}
      {children}
    </span>
  );
}

const TIER_TONE: Record<string, Tone> = { T1: "success", T2: "blue", T3: "cyan", T4: "muted" };

export function SourceBadge({ tier }: { tier: string | null | undefined }): JSX.Element {
  const tone = (tier && TIER_TONE[tier]) || "muted";
  return (
    <Badge tone={tone} icon="shield">
      {tier ?? "—"} · {tierLabel(tier)}
    </Badge>
  );
}
