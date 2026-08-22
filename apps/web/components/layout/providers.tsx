"use client";

import type { ReactNode } from "react";

import { AuthProvider } from "../../lib/auth-context";

export function Providers({ children }: { children: ReactNode }): JSX.Element {
  return <AuthProvider>{children}</AuthProvider>;
}
