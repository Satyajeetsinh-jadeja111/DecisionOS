"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMemo, useState } from "react";

import { AuthFrame } from "../../components/auth/auth-frame";
import { cn } from "../../lib/cn";
import { Button } from "../../components/ui/button";
import { InlineAlert } from "../../components/ui/feedback";
import { Field, Input } from "../../components/ui/input";
import { ApiError, api } from "../../lib/api";
import { useAuth } from "../../lib/auth-context";
import { useMutation } from "../../lib/hooks";

function strength(pw: string): { score: number; label: string } {
  let score = 0;
  if (pw.length >= 8) score++;
  if (pw.length >= 12) score++;
  if (/[a-z]/.test(pw) && /[A-Z]/.test(pw)) score++;
  if (/\d/.test(pw)) score++;
  if (/[^A-Za-z0-9]/.test(pw)) score++;
  const clamped = Math.min(score, 4);
  return { score: clamped, label: ["Too short", "Weak", "Fair", "Good", "Strong"][clamped]! };
}

const STRENGTH_COLOR = ["bg-danger", "bg-danger", "bg-warning", "bg-blue", "bg-success"];

export default function SignupPage(): JSX.Element {
  const router = useRouter();
  const { reload } = useAuth();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [org, setOrg] = useState("");
  const signup = useMutation(api.auth.signup);

  const pw = useMemo(() => strength(password), [password]);
  const tooShort = password.length > 0 && password.length < 8;

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (password.length < 8) return;
    try {
      await signup.mutate({
        name: name.trim(),
        email: email.trim().toLowerCase(),
        password,
        org_name: org.trim() || undefined,
      });
      await reload();
      router.push("/app");
    } catch {
      /* surfaced via signup.error */
    }
  };

  const message =
    signup.error instanceof ApiError
      ? signup.error.fieldMessage ?? signup.error.problem.detail ?? "Could not create your account."
      : signup.error
        ? "Could not reach DecisionOS."
        : null;

  return (
    <AuthFrame
      title="Create your workspace"
      subtitle="Start making transparent, evidence-backed decisions."
      footer={
        <>
          Already have an account?{" "}
          <Link href="/login" className="font-medium text-gold hover:underline">
            Sign in
          </Link>
        </>
      }
    >
      <form onSubmit={onSubmit} className="space-y-4" noValidate>
        {message ? <InlineAlert tone="danger">{message}</InlineAlert> : null}
        <Field label="Full name" required>
          {(id) => (
            <Input
              id={id}
              autoComplete="name"
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Jordan Rivera"
            />
          )}
        </Field>
        <Field label="Work email" required>
          {(id) => (
            <Input
              id={id}
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
            />
          )}
        </Field>
        <Field
          label="Password"
          required
          error={tooShort ? "Use at least 8 characters." : undefined}
          hint="At least 8 characters."
        >
          {(id) => (
            <Input
              id={id}
              type="password"
              autoComplete="new-password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Create a strong password"
            />
          )}
        </Field>
        {password.length > 0 ? (
          <div className="flex items-center gap-2">
            <div className="flex h-1.5 flex-1 gap-1">
              {[0, 1, 2, 3].map((i) => (
                <div
                  key={i}
                  className={cn(
                    "flex-1 rounded-full",
                    i < pw.score ? STRENGTH_COLOR[pw.score] : "bg-elevated",
                  )}
                />
              ))}
            </div>
            <span className="w-14 text-right text-[11px] text-muted">{pw.label}</span>
          </div>
        ) : null}
        <Field label="Organization" hint="Optional — defaults to your personal workspace.">
          {(id) => (
            <Input
              id={id}
              value={org}
              onChange={(e) => setOrg(e.target.value)}
              placeholder="Acme Capital"
            />
          )}
        </Field>
        <Button
          type="submit"
          variant="primary"
          size="lg"
          className="w-full"
          loading={signup.loading}
          disabled={password.length < 8}
        >
          Create account
        </Button>
      </form>
    </AuthFrame>
  );
}
