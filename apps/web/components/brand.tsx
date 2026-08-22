import { cn } from "../lib/cn";
import { Icon } from "./icons";

export function Logo({ size = 22 }: { size?: number }): JSX.Element {
  return (
    <span
      className="grid place-items-center rounded-md bg-gradient-to-br from-gold/25 to-blue/15 text-gold ring-1 ring-gold/30"
      style={{ width: size + 12, height: size + 12 }}
    >
      <Icon name="logo" size={size} />
    </span>
  );
}

export function Wordmark({
  collapsed,
  className,
}: {
  collapsed?: boolean;
  className?: string;
}): JSX.Element {
  return (
    <span className={cn("flex items-center gap-2.5", className)}>
      <Logo size={18} />
      {!collapsed ? (
        <span className="text-[15px] font-semibold tracking-tight text-text">
          Decision<span className="text-gold">OS</span>
        </span>
      ) : null}
    </span>
  );
}
