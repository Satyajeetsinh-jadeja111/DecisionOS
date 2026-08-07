# Security Policy

Security is a first-class concern for DecisionOS — the platform ingests
attacker-influenceable content and handles sensitive user data, so we treat
security seriously at every layer (see
[docs-v2/08-safety-and-security.md](docs-v2/08-safety-and-security.md)).

## Supported versions

The project is in **pre-implementation** (architecture frozen at V2 Lean
v2.0.0). Once released, supported versions will be listed here.

| Version | Supported |
|---------|-----------|
| Pre-release (design) | N/A — no deployed software yet |

## Reporting a vulnerability

**Please do NOT open a public GitHub issue for security vulnerabilities.**

Instead, report privately:

- **Email:** **[INSERT SECURITY CONTACT EMAIL]** (e.g. `security@decisionos.example`)
- Alternatively, use GitHub's **[Private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability)** if enabled on the repository.

Please include:

- A description of the vulnerability and its potential impact.
- Steps to reproduce (proof-of-concept if possible).
- Affected component/version and any relevant configuration.
- Your suggested remediation, if any.

## What to expect

| Stage | Target |
|-------|--------|
| Acknowledgement of your report | within **48 hours** |
| Initial assessment & severity triage | within **5 business days** |
| Status updates | at least every **7 days** until resolved |
| Fix / mitigation for critical issues | prioritized as soon as feasible |

We follow **coordinated disclosure**: we ask that you give us reasonable time to
investigate and remediate before any public disclosure. We are happy to
credit reporters who wish to be acknowledged.

## Scope

In scope: the DecisionOS application, API, infrastructure configuration, and
dependencies as used by this project.

Examples of especially relevant issues for DecisionOS:

- **Tenant isolation** bypass (cross-tenant data access / RLS bypass).
- **Prompt injection** that causes the AI pipeline to take unintended actions or
  leak data.
- **PII exposure** or data leakage via reports, exports, logs, or model calls.
- **SSRF / egress** abuse via the connector/fetch layer.
- Authentication / authorization flaws (token handling, RBAC).
- Secrets exposure.

## Out of scope

- Reports from automated scanners without a demonstrated, exploitable impact.
- Social engineering, physical attacks, or issues requiring privileged local
  access.
- Vulnerabilities in third-party services we do not control.

## Safe harbor

We will not pursue legal action against researchers who act in good faith,
follow this policy, avoid privacy violations and service disruption, and give us
a reasonable opportunity to remediate before disclosure.

> Replace the placeholder contact address above with a monitored security inbox
> before the repository is made public.
