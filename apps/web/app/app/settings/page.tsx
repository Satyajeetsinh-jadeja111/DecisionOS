"use client";

import { useState } from "react";

import { Icon } from "../../../components/icons";
import { Badge } from "../../../components/ui/badge";
import { Button } from "../../../components/ui/button";
import { Card, SectionTitle } from "../../../components/ui/card";
import { ErrorState, InlineAlert, Skeleton } from "../../../components/ui/feedback";
import { Field, Input } from "../../../components/ui/input";
import { api } from "../../../lib/api";
import type { Invitation } from "../../../lib/api";
import { useAuth } from "../../../lib/auth-context";
import { initials } from "../../../lib/format";
import { useMutation, useQuery } from "../../../lib/hooks";

function InviteMember(): JSX.Element {
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("member");
  const [invite, setInvite] = useState<Invitation | null>(null);
  const [copied, setCopied] = useState(false);
  const mut = useMutation((body: { email: string; role: string }) => api.org.invite(body));

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const inv = await mut.mutate({ email: email.trim().toLowerCase(), role });
    setInvite(inv);
    setEmail("");
  };
  const link = invite ? `${window.location.origin}/invite/${invite.token}` : "";

  return (
    <Card className="p-5">
      <SectionTitle sub="Invite a teammate to this organization.">Invite a member</SectionTitle>
      <form onSubmit={onSubmit} className="flex flex-wrap items-end gap-3">
        <div className="min-w-[220px] flex-1">
          <Field label="Email" required>
            {(id) => (
              <Input
                id={id}
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="teammate@example.com"
              />
            )}
          </Field>
        </div>
        <div className="w-36">
          <Field label="Role">
            {(id) => (
              <select
                id={id}
                value={role}
                onChange={(e) => setRole(e.target.value)}
                className="h-11 w-full rounded-md border border-border/60 bg-bg-2/60 px-3 text-sm text-text"
              >
                <option value="member">Member</option>
                <option value="viewer">Viewer</option>
                <option value="owner">Owner</option>
              </select>
            )}
          </Field>
        </div>
        <Button type="submit" variant="primary" loading={mut.loading} icon="plus">
          Invite
        </Button>
      </form>
      {mut.error ? (
        <div className="mt-3">
          <InlineAlert tone="danger">Could not create the invitation.</InlineAlert>
        </div>
      ) : null}
      {invite ? (
        <div className="mt-4">
          <InlineAlert tone="success">
            Invitation created for {invite.email} ({invite.role}). Share this single-use link:
          </InlineAlert>
          <div className="mt-2 flex flex-wrap items-center gap-3 rounded-md border border-border/50 bg-bg-2/50 p-3">
            <code className="min-w-0 flex-1 truncate font-mono text-[12px] text-muted">{link}</code>
            <Button
              size="sm"
              variant="subtle"
              icon={copied ? "check" : "share"}
              onClick={() => {
                void navigator.clipboard.writeText(link);
                setCopied(true);
                setTimeout(() => setCopied(false), 1500);
              }}
            >
              {copied ? "Copied" : "Copy link"}
            </Button>
          </div>
        </div>
      ) : null}
    </Card>
  );
}

export default function SettingsPage(): JSX.Element {
  const { me, role } = useAuth();
  const membersQ = useQuery((s) => api.org.members(s), []);
  const canManage = role === "owner";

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
      </section>

      {canManage ? (
        <section>
          <InviteMember />
        </section>
      ) : null}
    </div>
  );
}
