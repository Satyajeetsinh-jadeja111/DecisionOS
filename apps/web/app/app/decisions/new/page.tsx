"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { Icon } from "../../../../components/icons";
import type { IconName } from "../../../../components/icons";
import { Button } from "../../../../components/ui/button";
import { Card } from "../../../../components/ui/card";
import { InlineAlert } from "../../../../components/ui/feedback";
import { Field, Input, Textarea } from "../../../../components/ui/input";
import { ApiError, api } from "../../../../lib/api";
import { checklistLabel } from "../../../../lib/format";
import { useMutation } from "../../../../lib/hooks";

type Values = Record<string, string>;

interface FieldDef {
  name: string;
  label: string;
  required?: boolean;
  hint?: string;
  placeholder?: string;
  type?: string;
  textarea?: boolean;
}

interface DomainDef {
  key: string;
  icon: IconName;
  name: string;
  blurb: string;
  detailsTitle: string;
  fields: FieldDef[];
  checklist: string[];
  required: string[];
  title: (v: Values) => string;
  reviewRows: (v: Values) => [string, string][];
}

const DOMAINS: DomainDef[] = [
  {
    key: "property",
    icon: "building",
    name: "Property Intelligence",
    blurb: "Should I buy this property? Ownership, hazards, zoning, valuation.",
    detailsTitle: "Property information",
    fields: [
      { name: "address", label: "Address", required: true, placeholder: "12 Oak Street, Springfield" },
      { name: "budget", label: "Budget", type: "number", hint: "Optional — target purchase price." },
      { name: "intended_use", label: "Intended use", hint: "Optional.", placeholder: "Primary residence" },
      { name: "notes", label: "Notes", hint: "Optional context.", textarea: true },
    ],
    checklist: ["ownership_title", "encumbrances_liens", "zoning_legal_use", "hazard_flood", "valuation"],
    required: ["address"],
    title: (v) => (v.address?.trim() ? `Should I buy ${v.address.trim()}?` : "Property decision"),
    reviewRows: (v) => [
      ["Property", v.address?.trim() || "—"],
      ["Budget", v.budget?.trim() ? `$${Number(v.budget).toLocaleString()}` : "—"],
      ["Intended use", v.intended_use?.trim() || "—"],
    ],
  },
  {
    key: "business_location",
    icon: "overview",
    name: "Business Location Advisor",
    blurb:
      "Should I start this business here? Traffic, purchasing power, competition, available property, costs.",
    detailsTitle: "Business & location",
    fields: [
      { name: "business_type", label: "Business type", required: true, placeholder: "Coffee shop" },
      { name: "location", label: "Location", required: true, placeholder: "24 Market St, downtown" },
      { name: "budget", label: "Budget", type: "number", hint: "Optional — available capital." },
      {
        name: "target_customer",
        label: "Target customer",
        hint: "Optional.",
        placeholder: "Office workers, students",
      },
      { name: "notes", label: "Notes", hint: "Optional context.", textarea: true },
    ],
    checklist: [
      "foot_traffic",
      "purchasing_power",
      "competition",
      "property_availability",
      "operating_costs",
      "staffing",
      "regulatory",
      "accessibility",
    ],
    required: ["business_type", "location"],
    title: (v) =>
      v.business_type?.trim() && v.location?.trim()
        ? `Should I open a ${v.business_type.trim()} at ${v.location.trim()}?`
        : "Business location decision",
    reviewRows: (v) => [
      ["Business", v.business_type?.trim() || "—"],
      ["Location", v.location?.trim() || "—"],
      ["Budget", v.budget?.trim() ? `$${Number(v.budget).toLocaleString()}` : "—"],
      ["Target customer", v.target_customer?.trim() || "—"],
    ],
  },
];

const STEPS = ["Decision type", "Details", "Review"];

export default function NewDecisionPage(): JSX.Element {
  const router = useRouter();
  const [step, setStep] = useState(0);
  const [domainKey, setDomainKey] = useState<string | null>(null);
  const [values, setValues] = useState<Values>({});
  const create = useMutation(api.decisions.create);

  const domain = DOMAINS.find((d) => d.key === domainKey) ?? null;
  const set = (name: string, val: string) => setValues((v) => ({ ...v, [name]: val }));
  const canContinue = !!domain && domain.required.every((r) => (values[r] ?? "").trim().length > 0);

  const pickDomain = (key: string) => {
    setDomainKey(key);
    setValues({});
    setStep(1);
  };

  const submit = async () => {
    if (!domain) return;
    const inputs: Record<string, unknown> = {};
    for (const f of domain.fields) {
      const raw = (values[f.name] ?? "").trim();
      if (!raw) continue;
      inputs[f.name] = f.type === "number" ? Number(raw) : raw;
    }
    try {
      const decision = await create.mutate({
        domain_key: domain.key,
        title: domain.title(values),
        inputs,
      });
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
        <Link
          href="/app/decisions"
          className="inline-flex items-center gap-1.5 text-[13px] text-muted hover:text-text"
        >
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
            <span
              className={i <= step ? "text-[13px] text-text" : "hidden text-[13px] text-faint sm:inline"}
            >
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
            {DOMAINS.map((d) => (
              <button
                key={d.key}
                className="flex w-full items-center gap-4 rounded-lg border border-gold/30 bg-gold/5 p-4 text-left transition-colors hover:bg-gold/10"
                onClick={() => pickDomain(d.key)}
              >
                <span className="grid h-11 w-11 place-items-center rounded-lg border border-gold/30 bg-gold/10 text-gold">
                  <Icon name={d.icon} size={22} />
                </span>
                <span className="flex-1">
                  <span className="block text-[15px] font-semibold text-text">{d.name}</span>
                  <span className="block text-[13px] text-muted">{d.blurb}</span>
                </span>
                <Icon name="arrow-right" size={18} className="text-gold" />
              </button>
            ))}
          </div>
        ) : null}

        {step === 1 && domain ? (
          <div className="space-y-4">
            {domain.fields.map((f) => (
              <Field key={f.name} label={f.label} required={f.required} hint={f.hint}>
                {(id) =>
                  f.textarea ? (
                    <Textarea
                      id={id}
                      value={values[f.name] ?? ""}
                      onChange={(e) => set(f.name, e.target.value)}
                      placeholder={f.placeholder}
                    />
                  ) : (
                    <Input
                      id={id}
                      type={f.type}
                      min={f.type === "number" ? 0 : undefined}
                      value={values[f.name] ?? ""}
                      onChange={(e) => set(f.name, e.target.value)}
                      placeholder={f.placeholder}
                      autoComplete="off"
                    />
                  )
                }
              </Field>
            ))}
            <div className="flex justify-between pt-2">
              <Button variant="ghost" onClick={() => setStep(0)}>
                Back
              </Button>
              <Button
                variant="primary"
                disabled={!canContinue}
                onClick={() => setStep(2)}
                iconRight="arrow-right"
              >
                Review
              </Button>
            </div>
          </div>
        ) : null}

        {step === 2 && domain ? (
          <div className="space-y-5">
            <dl className="divide-y divide-border/40 rounded-lg border border-border/40">
              {[["Decision", domain.title(values)], ...domain.reviewRows(values)].map(([k, v]) => (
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
                {domain.checklist.map((c) => (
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
                These are research objectives — investigated when you run the analysis.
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
