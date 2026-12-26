# Architecture

## System diagram

```text
Visitor (guest or optional account)
  | React + TypeScript + Vite
  |-- localStorage: editable workload form
  |-- optional sign-in/register UI
  v
FastAPI API
  |-- Pydantic validation + IP rate limits
  |-- /ai/intake -> Gemini JSON extraction -> schema validation
  |                    `-> rule-based fallback on failure/no key
  |-- /workloads -> deterministic pricing + optimization engine
  |-- /reports -> SQLite public report record (PII excluded)
  |-- /leads -> SQLite lead record
  `-- /auth -> PBKDF2 password hash + signed session token
                         |
                         v
                       SQLite
```

## Data flow

1. The visitor describes one or more workloads in the form or uses plain-English intake.
2. The intake endpoint accepts at most 2,000 characters, calls Gemini only when configured and within its daily request budget, validates the JSON using the Pydantic schema, and otherwise returns a local extraction with a fallback mode.
3. The visitor reviews and edits the values in the form. The frontend persists the form in localStorage.
4. Each workload is posted to `/workloads`. Pydantic validates numeric ranges and enum-like values before deterministic cost calculations run.
5. The frontend aggregates line results and can store a shareable report. Public report data includes workloads and cost outputs, not lead email or company fields.
6. Lead details are stored separately. Account credentials are stored separately as PBKDF2 hashes; plaintext passwords are never stored.

## Stack choice

React 19, TypeScript, and Vite keep the UI typed and fast to iterate. FastAPI and Pydantic provide explicit API validation and a straightforward Python calculation engine. SQLite keeps the take-home runnable locally without a managed database dependency. For production with multiple API replicas, move reports, leads, users, rate-limit counters, and budget reservations to managed Postgres/Redis.

## Cost and latency bounds

- Plain-English input is capped at 2,000 characters by `IntakeRequest`.
- The HTTP middleware caps request bodies at 100 KB.
- `/ai/intake` has an in-process per-IP request limit of 10/minute.
- A daily budget guard reserves $0.01 per Gemini call and defaults to a $5/day reservation ceiling (500 calls). It releases the reservation on provider failure. This is a conservative request-reservation guard, not provider-billing reconciliation; configure a matching provider-side billing alert/limit as a second control.
- Model pricing and savings calculations are deterministic and do not invoke an LLM.

## Scaling to 10,000 reports/day

Replace SQLite with managed Postgres, put rate limiting and daily budget reservations in Redis or database transactions, use a background queue for report rendering and transactional email, cache the model catalogue, and serve the static frontend through a CDN. Add structured logs, request IDs, monitoring, retention controls, and database indexes. Recompute report outputs server-side before persistence rather than trusting client-submitted totals.

## Known limits

- Account tokens are optional and are not yet enforced as authorization on report ownership or workload APIs; the calculator remains guest-accessible by design.
- The current daily AI budget is an in-process reservation counter and resets on restart; use a durable shared ledger before deployment.
- Lead email delivery can use the Resend API when `RESEND_API_KEY`, `RESEND_FROM_EMAIL`, and `PUBLIC_APP_URL` are configured. Without these credentials, the lead is stored and the API reports that email was not sent.
- Pricing/model tiers are maintained as a snapshot and require a fresh official-source review before public production use.
- Deployment, Lighthouse scores, public repo, and demo video are not claimed until independently verified.
