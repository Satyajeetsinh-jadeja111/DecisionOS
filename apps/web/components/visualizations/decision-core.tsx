"use client";

import dynamic from "next/dynamic";
import { useEffect, useState } from "react";

import { DecisionCoreSVG } from "./decision-core-svg";
import type { CoreStatus } from "./decision-core-svg";

export type { CoreStatus } from "./decision-core-svg";

// WebGL scene is client-only + code-split, so three.js never loads on pages that
// don't render a core, and never runs on the server.
const Scene = dynamic(() => import("./decision-core-3d"), { ssr: false, loading: () => null });

function webglAvailable(): boolean {
  try {
    const c = document.createElement("canvas");
    return !!(c.getContext("webgl2") || c.getContext("webgl"));
  } catch {
    return false;
  }
}

/**
 * The "Decision Core". Renders a real animated WebGL scene when the device supports
 * it and motion is allowed; otherwise falls back to the SVG/CSS core (reduced-motion,
 * no WebGL, or SSR/first paint). Same props everywhere.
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
  const [use3d, setUse3d] = useState(false);

  useEffect(() => {
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    setUse3d(!reduced && webglAvailable());
  }, []);

  if (!use3d) {
    return <DecisionCoreSVG status={status} size={size} className={className} />;
  }

  return (
    <div
      className={className}
      style={{ width: size, height: size, position: "relative" }}
      aria-hidden="true"
    >
      {/* SVG paints instantly underneath while the WebGL scene streams in. */}
      <div style={{ position: "absolute", inset: 0 }}>
        <DecisionCoreSVG status={status} size={size} />
      </div>
      <div style={{ position: "absolute", inset: 0 }}>
        <Scene status={status} size={size} />
      </div>
    </div>
  );
}
