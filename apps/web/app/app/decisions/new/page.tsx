"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { Icon } from "../../../../components/icons";
import { Button } from "../../../../components/ui/button";
import { Card } from "../../../../components/ui/card";
import { InlineAlert } from "../../../../components/ui/feedback";
import { Field, Input, Textarea } from "../../../../components/ui/input";
import { ApiError, api } from "../../../../lib/api";
import { checklistLabel } from "../../../../lib/format";
import { useMutation } from "../../../../lib/hooks";

const CHECKLIST = [
  "ownership_title",
  "encumbrances_liens",
  "zoning_legal_use",
  "hazard_flood",
  "valuation",
];

const STEPS = ["Decision type", "Property information", "Review"];

export default function NewDecisionPage(): JSX.Element {
  const router = useRouter();
  const [step, setStep] = useState(0);
  const [address, setAddress] = useState("");
  const [budget, setBudget] = useState("");
  const [intendedUse, setIntendedUse] = useState("");
  const [notes, setNotes] = useState("");
  const create = useMutation(api.decisions.create);

  const title = address.trim() ? `Should I buy ${address.trim()}?` : "Property decision";
  const canContinue = address.trim().length > 0;

  const submit = async () => {
    const inputs: Record<string, unknown> = { address: address.trim() };
    if (budget.trim()) inputs.budget = Number(budget);
    if (intendedUse.trim()) inputs.intended_use = intendedUse.trim();
    if (notes.trim()) inputs.notes = notes.trim();
    try {
      const decision = await create.mutate({ domain_key: "property", title, inputs });
      router.push(`/app/decisions/${decision.id}`);
    } catch {
      /* surfaced via create.error */
    }
  };

  const message =
    create.error instanceof ApiError
      ? create.error.fieldMessage ?? create.error.problem.detail ?? "Could not create the decision."
      : create.error
        ? "Could not reach DecisionOS."
        : null;

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <Link href="/app/decisions" className="inline-flex items-center gap-1.5 text-[13px] text-muted hover:text-text">
          <Icon name="chevron-left" size={15} /> Decisions
        </Link>
        <h1 className="mt-2 font-serif text-3xl tracking-tight text-text">Create a decision</h1>
      </div>

      {/* progress */}
      <div className="flex items-center gap-2">
        {STEPS.map((label, i) => (
          <div key={label} className="flex flex-1 items-center gap-2">
            <div
              className={
                i <= step
                  ? "grid h-7 w-7 place-items-center rounded-full border border-gold/40 bg-gold/15 text-[12px] font-medium text-gold"
                  : "grid h-7 w-7 place-items-center rounded-full border border-border/50 text-[12px] text-faint"
              }
            >
              {i < step ? <Icon name="check" size={14} /> : i + 1}
            </div>
            <span className={i <= step ? "text-[13px] text-text" : "hidden text-[13px] text-faint sm:inline"}>
              {label}
            </span>
            {i < STEPS.length - 1 ? <div className="hairline h-px flex-1" /> : null}
          </div>
        ))}
      </div>

      <Card className="p-6">
        {message ? (
          <div className="mb-4">
            <InlineAlert tone="danger">{message}</InlineAlert>
          </div>
        ) : null}

        {step === 0 ? (
          <div className="space-y-3">
            <button
              className="flex w-full items-center gap-4 rounded-lg border border-gold/30 bg-gold/5 p-4 text-left"
              onClick={() => setStep(1)}
            >
              <span className="grid h-11 w-11 place-items-center rounded-lg border border-gold/30 bg-gold/10 text-gold">
                <Icon name="building" size={22} />
              </span>
              <span className="flex-1">
                <span className="block text-[15px] font-semibold text-text">Property Intelligence</span>
                <span className="block text-[13px] text-muted">
                  Should I buy this property? Ownership, hazards, zoning, valuation.
                </span>
              </span>
              <Icon name="arrow-right" size={18} className="text-gold" />
            </button>
            <p className="text-[12px] text-faint">
              More decision domains arrive in future milestones.
            </p>
          </div>
        ) : null}

        {step === 1 ? (
          <div className="space-y-4">
            <Field label="Address" required hint="The property under review.">
              {(id) => (
                <Input
                  id={id}
                  value={address}
                  onChange={(e) => setAddress(e.target.value)}
                  placeholder="12 Oak Street, Springfield"
                  autoComplete="off"
                />
              )}
            </Field>
            <Field label="Budget" hint="Optional — your target purchase price (USD).">
              {(id) => (
                <Input
                  id={id}
                  type="number"
                  min={0}
                  value={budget}
                  onChange={(e) => setBudget(e.target.value)}
                  placeholder="500000"
                />
              )}
            </Field>
            <Field label="Intended use" hint="Optional.">
              {(id) => (
                <Input
                  id={id}
                  value={intendedUse}
                  onChange={(e) => setIntendedUse(e.target.value)}
                  placeholder="Primary residence"
                />
              )}
            </Field>
            <Field label="Notes" hint="Optional context for the analysis.">
              {(id) => (
                <Textarea
                  id={id}
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="Anything else worth knowing…"
                />
              )}
            </Field>
            <div className="flex justify-between pt-2">
              <Button variant="ghost" onClick={() => setStep(0)}>
                Back
              </Button>
              <Button variant="primary" disabled={!canContinue} onClick={() => setStep(2)} iconRight="arrow-right">
                Review
              </Button>
            </div>
          </div>
        ) : null}

        {step === 2 ? (
          <div className="space-y-5">
            <dl className="divide-y divide-border/40 rounded-lg border border-border/40">
              {[
                ["Decision", title],
                ["Property", address.trim()],
                ["Budget", budget.trim() ? `$${Number(budget).toLocaleString()}` : "—"],
                ["Intended use", intendedUse.trim() || "—"],
              ].map(([k, v]) => (
                <div key={k} className="flex items-center justify-between gap-4 px-4 py-3">
                  <dt className="text-[13px] text-muted">{k}</dt>
                  <dd className="text-right text-[14px] text-text">{v}</dd>
                </div>
              ))}
            </dl>
            <div>
              <div className="mb-2 text-[12px] font-medium uppercase tracking-wide text-faint">
                Research checklist
              </div>
              <div className="flex flex-wrap gap-2">
                {CHECKLIST.map((c) => (
                  <span
                    key={c}
                    className="inline-flex items-center gap-1.5 rounded-md border border-border/50 bg-elevated px-2.5 py-1 text-[12px] text-muted"
                  >
                    <Icon name="search" size={12} className="text-faint" />
                    {checklistLabel(c)}
                  </span>
                ))}
              </div>
              <p className="mt-2 text-[12px] text-faint">
                These are research objectives — they are investigated when you run the analysis.
              </p>
            </div>
            <div className="flex justify-between pt-2">
              <Button variant="ghost" onClick={() => setStep(1)}>
                Back
              </Button>
              <Button variant="primary" onClick={submit} loading={create.loading} icon="check">
                Create Decision
              </Button>
            </div>
          </div>
        ) : null}
      </Card>
    </div>
  );
}
