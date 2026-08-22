import type { ReactNode } from "react";

import { ApiError } from "../../lib/api";
import { cn } from "../../lib/cn";
import { Icon } from "../icons";
import type { IconName } from "../icons";
import { Button } from "./button";

export function Skeleton({ className }: { className?: string }): JSX.Element {
  return (
    <div className={cn("relative overflow-hidden rounded-md bg-elevated/70", className)}>
      <div className="absolute inset-0 -translate-x-full animate-shimmer bg-gradient-to-r from-transparent via-white/5 to-transparent" />
    </div>
  );
}

export function Spinner({ size = 18 }: { size?: number }): JSX.Element {
  return <Icon name="logo" size={size} className="animate-spin-slow text-blue" />;
}

export function EmptyState({
  icon = "sparkle",
  title,
  description,
  action,
}: {
  icon?: IconName;
  title: string;
  description?: string;
  action?: ReactNode;
}): JSX.Element {
  return (
    <div className="flex flex-col items-center justify-center rounded-lg border border-dashed border-border/50 px-6 py-14 text-center">
      <div className="mb-4 grid h-12 w-12 place-items-center rounded-xl border border-border/50 bg-elevated text-blue">
        <Icon name={icon} size={22} />
      </div>
      <h3 className="font-serif text-xl text-text">{title}</h3>
      {description ? <p className="mt-1.5 max-w-sm text-sm text-muted">{description}</p> : null}
      {action ? <div className="mt-5">{action}</div> : null}
    </div>
  );
}

/** Human-readable error surface. Maps common API problems to calm copy. */
export function ErrorState({
  error,
  onRetry,
}: {
  error: Error | undefined;
  onRetry?: () => void;
}): JSX.Element {
  let title = "Something went wrong";
  let message = "DecisionOS encountered an unexpected problem.";
  if (error instanceof ApiError) {
    if (error.isForbidden) {
      title = "Not permitted";
      message = "You don't have permission to view this.";
    } else if (error.isNotFound) {
      title = "Not found";
      message = "We couldn't find what you were looking for.";
    } else if (error.isRateLimited) {
      title = "Slow down";
      message = `You're moving faster than the research system allows.${
        error.retryAfter ? ` Try again in ${error.retryAfter}s.` : ""
      }`;
    } else if (error.status === 0) {
      title = "Can't reach DecisionOS";
      message = "The API is unreachable. Check that the backend is running.";
    } else {
      message = error.problem.detail ?? message;
    }
  }
  return (
    <div className="flex flex-col items-center justify-center rounded-lg border border-danger/25 bg-danger/5 px-6 py-12 text-center">
      <div className="mb-3 grid h-11 w-11 place-items-center rounded-xl border border-danger/30 bg-danger/10 text-danger">
        <Icon name="alert" size={20} />
      </div>
      <h3 className="text-base font-semibold text-text">{title}</h3>
      <p className="mt-1 max-w-sm text-sm text-muted">{message}</p>
      {onRetry ? (
        <Button className="mt-4" size="sm" onClick={onRetry}>
          Try again
        </Button>
      ) : null}
    </div>
  );
}

export function InlineAlert({
  tone = "info",
  children,
}: {
  tone?: "info" | "warning" | "danger" | "success";
  children: ReactNode;
}): JSX.Element {
  const map = {
    info: "border-blue/25 bg-blue/8 text-blue",
    warning: "border-warning/25 bg-warning/8 text-warning",
    danger: "border-danger/25 bg-danger/8 text-danger",
    success: "border-success/25 bg-success/8 text-success",
  } as const;
  const icon: IconName = tone === "success" ? "check" : tone === "info" ? "info" : "alert";
  return (
    <div className={cn("flex items-start gap-2.5 rounded-md border px-3.5 py-2.5 text-[13px]", map[tone])}>
      <Icon name={icon} size={16} className="mt-0.5 shrink-0" />
      <div className="text-text/90">{children}</div>
    </div>
  );
}
