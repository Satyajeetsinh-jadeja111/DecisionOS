"use client";

import type { ReactNode } from "react";

import { AppShell } from "../../components/layout/app-shell";
import { AuthGuard } from "../../components/layout/auth-guard";

export default function AppLayout({ children }: { children: ReactNode }): JSX.Element {
  return (
    <AuthGuard>
      <AppShell>{children}</AppShell>
    </AuthGuard>
  );
}
