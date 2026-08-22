"use client";

import { Icon } from "../../../components/icons";
import { Badge } from "../../../components/ui/badge";
import { Card, SectionTitle } from "../../../components/ui/card";
import { ErrorState, Skeleton } from "../../../components/ui/feedback";
import { api } from "../../../lib/api";
import { useAuth } from "../../../lib/auth-context";
import { initials } from "../../../lib/format";
import { useQuery } from "../../../lib/hooks";

export default function SettingsPage(): JSX.Element {
  const { me, role } = useAuth();
  const membersQ = useQuery((s) => api.org.members(s), []);

  return (
    <div className="mx-auto max-w-3xl space-y-8">
      <h1 className="font-serif text-3xl tracking-tight text-text">Settings</h1>

      <section>
        <SectionTitle>Profile</SectionTitle>
        <Card className="flex items-center gap-4 p-5">
          <span className="grid h-12 w-12 place-items-center rounded-lg bg-gradient-to-br from-gold/30 to-blue/20 text-[15px] font-semibold text-text">
            {initials(me?.user.name, me?.user.email)}
          </span>
          <div className="min-w-0">
            <div className="text-[15px] font-medium text-text">{me?.user.name}</div>
            <div className="truncate text-[13px] text-muted">{me?.user.email}</div>
          </div>
          <Badge tone="muted" className="ml-auto capitalize">
            {role}
          </Badge>
        </Card>
      </section>

      <section>
        <SectionTitle>Organization</SectionTitle>
        <Card className="p-5">
          <div className="flex items-center gap-3">
            <span className="grid h-10 w-10 place-items-center rounded-lg border border-border/50 bg-elevated text-gold">
              <Icon name="building" size={18} />
            </span>
            <div>
              <div className="text-[15px] font-medium text-text">{me?.org.name}</div>
              <div className="text-[12px] text-faint">Plan: {me?.org.plan}</div>
            </div>
          </div>
        </Card>
      </section>

      <section id="members">
        <SectionTitle sub="People with access to this organization.">Members</SectionTitle>
        {membersQ.loading ? (
          <Skeleton className="h-24" />
        ) : membersQ.error ? (
          <ErrorState error={membersQ.error} onRetry={membersQ.reload} />
        ) : (
          <Card className="divide-y divide-border/40">
            {(membersQ.data ?? []).map((m) => (
              <div key={m.user_id} className="flex items-center justify-between px-5 py-3.5">
                <div className="flex items-center gap-3">
                  <span className="grid h-8 w-8 place-items-center rounded-md bg-elevated text-[11px] text-muted">
                    <Icon name="user" size={15} />
                  </span>
                  <code className="font-mono text-[12.5px] text-muted">
                    {m.user_id.slice(0, 8)}…
                  </code>
                </div>
                <Badge tone={m.role === "owner" ? "gold" : "muted"} className="capitalize">
                  {m.role}
                </Badge>
              </div>
            ))}
          </Card>
        )}
        <p className="mt-2 text-[12px] text-faint">
          Inviting and managing members is available through the API today; management UI arrives in a
          later milestone.
        </p>
      </section>
    </div>
  );
}
