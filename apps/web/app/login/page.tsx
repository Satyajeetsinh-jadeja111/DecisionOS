"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { AuthFrame } from "../../components/auth/auth-frame";
import { Button } from "../../components/ui/button";
import { InlineAlert } from "../../components/ui/feedback";
import { Field, Input } from "../../components/ui/input";
import { ApiError, api } from "../../lib/api";
import { useAuth } from "../../lib/auth-context";
import { useMutation } from "../../lib/hooks";

export default function LoginPage(): JSX.Element {
  const router = useRouter();
  const { reload } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const login = useMutation(api.auth.login);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await login.mutate({ email: email.trim().toLowerCase(), password });
      await reload();
      const next = new URLSearchParams(window.location.search).get("next");
      router.push(next && next.startsWith("/app") ? next : "/app");
    } catch {
      /* surfaced via login.error */
    }
  };

  const message =
    login.error instanceof ApiError
      ? login.error.status === 401
        ? "Incorrect email or password."
        : login.error.problem.detail ?? "Sign in failed."
      : login.error
        ? "Could not reach DecisionOS."
        : null;

  return (
    <AuthFrame
      title="Welcome back"
      subtitle="Sign in to your decision intelligence workspace."
      footer={
        <>
          New to DecisionOS?{" "}
          <Link href="/signup" className="font-medium text-gold hover:underline">
            Create an account
          </Link>
        </>
      }
    >
      <form onSubmit={onSubmit} className="space-y-4" noValidate>
        {message ? <InlineAlert tone="danger">{message}</InlineAlert> : null}
        <Field label="Email" required>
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
        <Field label="Password" required>
          {(id) => (
            <Input
              id={id}
              type="password"
              autoComplete="current-password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
            />
          )}
        </Field>
        <Button type="submit" variant="primary" size="lg" className="w-full" loading={login.loading}>
          Sign in
        </Button>
      </form>
    </AuthFrame>
  );
}
