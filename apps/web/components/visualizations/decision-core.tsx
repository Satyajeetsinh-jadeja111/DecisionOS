"use client";

import { useEffect, useRef, useState } from "react";

import { cn } from "../../lib/cn";

export type CoreStatus = "idle" | "running" | "success" | "warning" | "error";

const STATUS_COLOR: Record<CoreStatus, string> = {
  idle: "var(--blue)",
  running: "var(--cyan)",
  success: "var(--gold)",
  warning: "var(--warning)",
  error: "var(--danger)",
};

/**
 * The "Decision Core" — a refined crystalline intelligence core with thin gold/blue
 * orbiting evidence nodes. Pure SVG + CSS (no WebGL dependency), so it renders
 * everywhere and degrades gracefully. Honors prefers-reduced-motion (no rotation /
 * parallax). A three.js version could later swap in behind the same props.
 */
export function DecisionCore({
  status = "idle",
  size = 260,
  className,
}: {
  status?: CoreStatus;
  size?: number;
  className?: string;
}): JSX.Element {
  const ref = useRef<HTMLDivElement>(null);
  const [reduced, setReduced] = useState(false);
  const [tilt, setTilt] = useState({ x: 0, y: 0 });

  useEffect(() => {
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    setReduced(mq.matches);
    const onChange = () => setReduced(mq.matches);
    mq.addEventListener("change", onChange);
    return () => mq.removeEventListener("change", onChange);
  }, []);

  const onMove = (e: React.MouseEvent) => {
    if (reduced) return;
    const el = ref.current;
    if (!el) return;
    const r = el.getBoundingClientRect();
    const px = (e.clientX - r.left) / r.width - 0.5;
    const py = (e.clientY - r.top) / r.height - 0.5;
    setTilt({ x: py * -8, y: px * 8 });
  };

  const color = STATUS_COLOR[status];
  const nodeColor = status === "idle" ? "var(--blue)" : color;

  return (
    <div
      ref={ref}
      onMouseMove={onMove}
      onMouseLeave={() => setTilt({ x: 0, y: 0 })}
      className={cn("relative select-none", status === "running" && !reduced && "dc-running", className)}
      style={{ width: size, height: size, perspective: 900 }}
      aria-hidden="true"
    >
      {/* ambient glow */}
      <div
        className="pointer-events-none absolute inset-0 rounded-full blur-2xl transition-opacity duration-700"
        style={{
          background: `radial-gradient(circle at 50% 45%, rgb(${color} / ${
            status === "idle" ? 0.16 : 0.26
          }), transparent 62%)`,
        }}
      />
      <div
        style={{
          transform: reduced ? undefined : `rotateX(${tilt.x}deg) rotateY(${tilt.y}deg)`,
          transition: "transform 0.5s cubic-bezier(0.16,1,0.3,1)",
        }}
      >
        <svg viewBox="0 0 200 200" width={size} height={size} className="overflow-visible">
          <defs>
            <radialGradient id="dc-sphere" cx="42%" cy="38%" r="72%">
              <stop offset="0%" stopColor="rgb(var(--elevated))" />
              <stop offset="55%" stopColor="rgb(var(--bg-2))" />
              <stop offset="100%" stopColor="rgb(var(--bg))" />
            </radialGradient>
            <linearGradient id="dc-ring" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stopColor={`rgb(${color})`} stopOpacity="0.9" />
              <stop offset="100%" stopColor={`rgb(${color})`} stopOpacity="0.25" />
            </linearGradient>
          </defs>

          {/* orbital paths + nodes */}
          {[
            { rx: 92, ry: 34, cls: "dc-orbit", rot: 0, nodes: 3 },
            { rx: 78, ry: 60, cls: "dc-orbit-rev", rot: 60, nodes: 2 },
            { rx: 60, ry: 88, cls: "dc-orbit", rot: 120, nodes: 2 },
          ].map((o, i) => (
            <g key={i} transform={`rotate(${o.rot} 100 100)`}>
              <ellipse
                cx="100"
                cy="100"
                rx={o.rx}
                ry={o.ry}
                fill="none"
                stroke="rgb(var(--border) / 0.28)"
                strokeWidth="0.75"
              />
              <g className={o.cls}>
                {Array.from({ length: o.nodes }).map((_, n) => {
                  const a = (n / o.nodes) * Math.PI * 2;
                  // Round to keep SSR + client render byte-identical (no hydration warning).
                  const cx = Math.round((100 + Math.cos(a) * o.rx) * 100) / 100;
                  const cy = Math.round((100 + Math.sin(a) * o.ry) * 100) / 100;
                  return (
                    <circle
                      key={n}
                      cx={cx}
                      cy={cy}
                      r="4"
                      fill={`rgb(${nodeColor})`}
                      style={
                        status === "running" && !reduced
                          ? { animation: `dc-pulse ${1.6 + i * 0.4}s ease-in-out infinite` }
                          : undefined
                      }
                    />
                  );
                })}
              </g>
            </g>
          ))}

          {/* crystalline core */}
          <circle cx="100" cy="100" r="30" fill="url(#dc-sphere)" stroke="rgb(var(--border) / 0.4)" />
          <circle
            cx="100"
            cy="100"
            r="30"
            fill="none"
            stroke="url(#dc-ring)"
            strokeWidth="2"
            className={status === "running" && !reduced ? "animate-breathe" : undefined}
            style={{ transformBox: "fill-box", transformOrigin: "center" }}
          />
          <path d="M100 74 L118 100 L100 126 L82 100 Z" fill="rgb(var(--text) / 0.05)" stroke={`rgb(${color} / 0.5)`} strokeWidth="0.75" />
          <circle cx="100" cy="100" r="5.5" fill={`rgb(${color})`} />
          <circle cx="93" cy="92" r="9" fill="rgb(var(--text) / 0.06)" />
        </svg>
      </div>
    </div>
  );
}
