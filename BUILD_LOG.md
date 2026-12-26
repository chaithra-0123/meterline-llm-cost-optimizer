# Build Log

**Project:** Meterline — LLM Cost Optimizer

The entries below are a reconstruction from the available project files and conversation notes. Exact daily hours and commit timestamps were not retained, so they are explicitly marked as untracked rather than invented. Replace these entries with the author's own dated records and reconcile them with `git log` before submission.

## Day 1 — 2026-12-20
**Hours worked:** Not tracked (reconstruction)
**Shipped today:** Initial React/FastAPI application structure, workload form, and early cost calculation flow were present in the working project.
**Learned:** Token cost is calculated separately for input and output token volume.
**Stuck on:** Translating model pricing and quality expectations into a defensible recommendation rule.
**Tomorrow:** Continue workload validation and the deterministic optimization flow.

## Day 2 — 2026-12-21
**Hours worked:** Not tracked (reconstruction)
**Shipped today:** Multi-line workload entry and local form persistence were developed in the project.
**Learned:** Persisting editable state avoids losing a user's workload when the page reloads.
**Stuck on:** Keeping workload fields consistent between frontend and backend schemas.
**Tomorrow:** Complete intake and review the results flow.

## Day 3 — 2026-12-22
**Hours worked:** Not tracked (reconstruction)
**Shipped today:** Plain-English intake and a rule-based fallback path were added; backend tests cover extraction validation and fallback behavior.
**Learned:** AI output must be validated before it becomes structured application data.
**Stuck on:** Handling ambiguous descriptions and missing token counts.
**Tomorrow:** Continue the optimization engine and test cost-lever interactions.

## Day 4 — 2026-12-23
**Hours worked:** Not tracked (reconstruction)
**Shipped today:** Model pricing catalogue and sequential model, routing, caching, batch, and committed-capacity calculations were present in the backend.
**Learned:** Sequential discounts reduce double counting, but the assumed order and eligibility need to be visible to users.
**Stuck on:** Verifying every model's current price and quality-tier evidence against official sources.
**Tomorrow:** Improve report and lead capture paths and document remaining limits.

## Day 5 — 2026-12-24
**Hours worked:** Not tracked (reconstruction)
**Shipped today:** Shareable report storage, lead capture, and existing automated tests were present; documentation drafts were started.
**Learned:** Public report payloads must be separated from personal lead information.
**Stuck on:** Transactional email, dynamic social preview images, and deployment configuration.
**Tomorrow:** Review the complete project, close validation gaps, and run tests.

## Day 6 — 2026-12-25
**Hours worked:** Not tracked (current implementation session)
**Shipped today:** Added optional account registration/login with server-side password hashing, redesigned the landing page, added API environment configuration, AI request reservation guard, auth tests, CI workflow, and root-level documentation.
**Learned:** Optional account UX must not block the assignment's guest-first path; a local budget counter is not a production billing ledger.
**Stuck on:** Frontend dependency installation timed out in this environment; current pricing catalog and deployment still need independent verification.
**Tomorrow:** Install frontend dependencies in a network-enabled environment, run build/lint, verify prices, capture real screenshots, and deploy.
