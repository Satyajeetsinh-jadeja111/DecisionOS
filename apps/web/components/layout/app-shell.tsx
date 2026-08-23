"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import type { ReactNode } from "react";

import { useAuth } from "../../lib/auth-context";
import { cn } from "../../lib/cn";
import { initials } from "../../lib/format";
import { Wordmark } from "../brand";
import { Icon } from "../icons";
import type { IconName } from "../icons";
import { ThemeToggle } from "../theme-toggle";
import { CommandPalette } from "./command-palette";

interface NavItem {
  label: string;
  icon: IconName;
  href?: string;
  soon?: boolean;
}
const NAV: { title: string | null; items: NavItem[] }[] = [
  {
    title: null,
    items: [
      { label: "Overview", icon: "overview", href: "/app" },
      { label: "Decisions", icon: "decisions", href: "/app/decisions" },
    ],
  },
  {
    title: "Intelligence",
    items: [
      { label: "Evidence", icon: "evidence", soon: true },
      { label: "Reports", icon: "reports", soon: true },
      { label: "Research Runs", icon: "runs", soon: true },
      { label: "Sources", icon: "sources", soon: true },
    ],
  },
  {
    title: "Organization",
    items: [
      { label: "Members", icon: "members", href: "/app/settings" },
      { label: "Billing", icon: "wallet", href: "/app/billing" },
      { label: "Settings", icon: "settings", href: "/app/settings" },
    ],
  },
];

function isActive(pathname: string, href: string): boolean {
  if (href === "/app") return pathname === "/app";
  return pathname.startsWith(href);
}

function SidebarContent({
  collapsed,
  pathname,
  onNavigate,
}: {
  collapsed: boolean;
  pathname: string;
  onNavigate?: () => void;
}): JSX.Element {
  return (
    <nav className="flex flex-1 flex-col gap-6 overflow-y-auto px-3 py-4">
      {NAV.map((section) => (
        <div key={section.title ?? "main"} className="space-y-1">
          {section.title && !collapsed ? (
            <div className="px-3 pb-1 text-[10px] font-semibold uppercase tracking-[0.14em] text-faint">
              {section.title}
            </div>
          ) : null}
          {section.items.map((item) => {
            const active = item.href ? isActive(pathname, item.href) : false;
            const content = (
              <span
                className={cn(
                  "group flex items-center gap-3 rounded-md px-3 py-2 text-[13.5px] transition-colors",
                  active
                    ? "bg-elevated text-text"
                    : item.soon
                      ? "text-faint"
                      : "text-muted hover:bg-elevated/60 hover:text-text",
                  collapsed && "justify-center px-0",
                )}
                title={collapsed ? item.label : undefined}
              >
                {active ? (
                  <span className="absolute left-0 h-5 w-0.5 rounded-r bg-gold" />
                ) : null}
                <Icon name={item.icon} size={18} className={active ? "text-gold" : ""} />
                {!collapsed ? (
                  <span className="flex-1">{item.label}</span>
                ) : null}
                {!collapsed && item.soon ? (
                  <span className="rounded bg-elevated px-1.5 py-0.5 text-[10px] text-faint">
                    soon
                  </span>
                ) : null}
              </span>
            );
            return item.href ? (
              <Link
                key={item.label}
                href={item.href}
                onClick={onNavigate}
                className="relative block focus:outline-none"
              >
                {content}
              </Link>
            ) : (
              <div key={item.label} className="relative cursor-default select-none" aria-disabled>
                {content}
              </div>
            );
          })}
        </div>
      ))}
      {!collapsed ? (
        <p className="mt-auto px-3 text-[11px] leading-relaxed text-faint">
          More sections arrive with later milestones. Evidence, claims &amp; reports live inside each
          decision today.
        </p>
      ) : null}
    </nav>
  );
}

function UserMenu(): JSX.Element {
  const { me, role, signOut } = useAuth();
  const [open, setOpen] = useState(false);
  const router = useRouter();
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", onClick);
    return () => document.removeEventListener("mousedown", onClick);
  }, []);

  return (
    <div className="relative" ref={ref}>
      <button
        onClick={() => setOpen((o) => !o)}
        className="flex items-center gap-2 rounded-md py-1 pl-1 pr-2 transition-colors hover:bg-elevated"
        aria-haspopup="menu"
        aria-expanded={open}
      >
        <span className="grid h-8 w-8 place-items-center rounded-md bg-gradient-to-br from-gold/30 to-blue/20 text-[12px] font-semibold text-text">
          {initials(me?.user.name, me?.user.email)}
        </span>
        <Icon name="chevron-down" size={14} className="text-faint" />
      </button>
      {open ? (
        <div
          role="menu"
          className="absolute right-0 z-40 mt-2 w-60 overflow-hidden rounded-lg border border-border/60 bg-surface shadow-panel"
        >
          <div className="border-b border-border/40 p-3">
            <div className="truncate text-sm font-medium text-text">{me?.user.name}</div>
            <div className="truncate text-[12px] text-muted">{me?.user.email}</div>
            <div className="mt-1.5 inline-flex rounded bg-elevated px-1.5 py-0.5 text-[11px] capitalize text-faint">
              {role}
            </div>
          </div>
          <button
            role="menuitem"
            onClick={async () => {
              await signOut();
              router.push("/login");
            }}
            className="flex w-full items-center gap-2.5 px-3 py-2.5 text-left text-[13px] text-muted transition-colors hover:bg-elevated hover:text-text"
          >
            <Icon name="signout" size={16} />
            Sign out
          </button>
        </div>
      ) : null}
    </div>
  );
}

export function AppShell({ children }: { children: ReactNode }): JSX.Element {
  const { me } = useAuth();
  const pathname = usePathname();
  const [collapsed, setCollapsed] = useState(false);
  const [drawer, setDrawer] = useState(false);
  const [palette, setPalette] = useState(false);

  useEffect(() => {
    try {
      setCollapsed(localStorage.getItem("decisionos-sidebar") === "collapsed");
    } catch {
      /* ignore */
    }
  }, []);
  useEffect(() => setDrawer(false), [pathname]);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setPalette((p) => !p);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const toggleCollapsed = () => {
    setCollapsed((c) => {
      const next = !c;
      try {
        localStorage.setItem("decisionos-sidebar", next ? "collapsed" : "expanded");
      } catch {
        /* ignore */
      }
      return next;
    });
  };

  return (
    <div className="min-h-screen">
      {/* Desktop sidebar */}
      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-30 hidden flex-col border-r border-border/50 bg-bg-2/60 backdrop-blur-sm md:flex print:hidden",
          collapsed ? "w-[72px]" : "w-[260px]",
        )}
      >
        <div className={cn("flex h-16 items-center border-b border-border/50 px-4", collapsed && "justify-center px-0")}>
          <Wordmark collapsed={collapsed} />
        </div>
        <SidebarContent collapsed={collapsed} pathname={pathname} />
        <button
          onClick={toggleCollapsed}
          className="flex h-11 items-center justify-center border-t border-border/50 text-faint transition-colors hover:text-text"
          aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
        >
          <Icon name={collapsed ? "chevron-right" : "chevron-left"} size={16} />
        </button>
      </aside>

      {/* Mobile drawer */}
      {drawer ? (
        <div className="fixed inset-0 z-40 md:hidden">
          <div className="absolute inset-0 bg-black/60" onClick={() => setDrawer(false)} />
          <aside className="absolute inset-y-0 left-0 flex w-[260px] flex-col border-r border-border/50 bg-bg-2 animate-fade-in">
            <div className="flex h-16 items-center border-b border-border/50 px-4">
              <Wordmark />
            </div>
            <SidebarContent collapsed={false} pathname={pathname} onNavigate={() => setDrawer(false)} />
          </aside>
        </div>
      ) : null}

      {/* Main column */}
      <div className={cn("flex min-h-screen flex-col transition-[padding] print:!pl-0", collapsed ? "md:pl-[72px]" : "md:pl-[260px]")}>
        <header className="sticky top-0 z-20 flex h-16 items-center gap-3 border-b border-border/50 bg-bg/80 px-4 backdrop-blur-md sm:px-6 print:hidden">
          <button
            className="grid h-9 w-9 place-items-center rounded-md text-muted hover:bg-elevated md:hidden"
            onClick={() => setDrawer(true)}
            aria-label="Open navigation"
          >
            <Icon name="menu" size={18} />
          </button>
          <button
            onClick={() => setPalette(true)}
            className="hidden h-9 items-center gap-2 rounded-md border border-border/50 bg-surface/60 px-3 text-[13px] text-faint transition-colors hover:text-muted sm:flex"
          >
            <Icon name="search" size={15} />
            Search…
            <span className="ml-2 rounded border border-border/60 bg-elevated px-1.5 py-0.5 font-mono text-[10px]">
              ⌘K
            </span>
          </button>
          <div className="ml-auto flex items-center gap-2">
            <span className="hidden items-center gap-2 rounded-md border border-border/50 bg-surface/60 px-2.5 py-1.5 text-[12px] text-muted sm:flex">
              <Icon name="building" size={14} className="text-faint" />
              {me?.org.name}
            </span>
            <ThemeToggle />
            <UserMenu />
          </div>
        </header>
        <main className="flex-1 px-4 py-6 sm:px-6 lg:px-8">{children}</main>
      </div>

      <CommandPalette open={palette} onClose={() => setPalette(false)} />
    </div>
  );
}
