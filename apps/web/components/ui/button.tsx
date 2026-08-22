import { forwardRef } from "react";
import type { ButtonHTMLAttributes } from "react";

import { cn } from "../../lib/cn";
import { Icon } from "../icons";
import type { IconName } from "../icons";

type Variant = "primary" | "secondary" | "ghost" | "danger" | "subtle";
type Size = "sm" | "md" | "lg";

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: Size;
  loading?: boolean;
  icon?: IconName;
  iconRight?: IconName;
}

const VARIANTS: Record<Variant, string> = {
  primary:
    "bg-gold text-[#0B1628] hover:bg-gold-soft shadow-glow font-medium disabled:opacity-60",
  secondary:
    "bg-elevated text-text border border-border/60 hover:border-border hover:bg-elevated/80",
  ghost: "text-muted hover:text-text hover:bg-elevated/60",
  danger: "bg-danger/15 text-danger border border-danger/30 hover:bg-danger/25",
  subtle: "bg-blue/10 text-blue border border-blue/25 hover:bg-blue/20",
};

const SIZES: Record<Size, string> = {
  sm: "h-8 px-3 text-[13px] gap-1.5 rounded-md",
  md: "h-10 px-4 text-sm gap-2 rounded-md",
  lg: "h-12 px-6 text-[15px] gap-2 rounded-lg",
};

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(function Button(
  { variant = "secondary", size = "md", loading, icon, iconRight, className, children, disabled, ...props },
  ref,
) {
  return (
    <button
      ref={ref}
      disabled={disabled || loading}
      className={cn(
        "inline-flex items-center justify-center whitespace-nowrap transition-all duration-150 active:scale-[0.98] disabled:cursor-not-allowed disabled:active:scale-100",
        VARIANTS[variant],
        SIZES[size],
        className,
      )}
      {...props}
    >
      {loading ? (
        <Icon name="logo" size={size === "sm" ? 14 : 16} className="animate-spin-slow" />
      ) : icon ? (
        <Icon name={icon} size={size === "sm" ? 14 : 16} />
      ) : null}
      {children}
      {iconRight && !loading ? <Icon name={iconRight} size={size === "sm" ? 14 : 16} /> : null}
    </button>
  );
});
