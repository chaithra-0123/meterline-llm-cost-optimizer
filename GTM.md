# Go-to-Market Plan

## Exact initial customer

The first target is a **founding engineer or hands-on engineering lead at a 5–30 person B2B SaaS company** that has shipped at least one LLM-powered feature and pays its own API invoices. This person owns reliability and infrastructure decisions but does not have a dedicated ML platform team. The target is deliberately narrower than “AI startups”: a team with recurring production traffic, a visible monthly bill, and authority to change model routing.

## Trigger moment and search intent

The trigger is the first unexpectedly large provider invoice after a product launch, a traffic spike, or a new feature rollout. The engineer opens the provider billing dashboard, sees that one model is being used for every request, and searches for phrases such as “reduce OpenAI API cost”, “LLM cost optimization”, “cheaper model for support bot”, or “prompt caching savings calculator”. Meterline should answer that intent immediately with a no-login cost estimate before asking for contact details.

## Where the target spends time

The initial distribution focus is one channel: **technical founder and developer communities on Hacker News**. Relevant launch surfaces include Show HN, Ask HN threads about LLM inference costs, and discussions linked from engineering blogs. Supporting places to learn from—not separate paid acquisition channels—include r/LocalLLaMA, r/MachineLearning, and provider engineering forums. Posts should be useful first: publish a transparent explanation of the calculation assumptions and invite engineers to test their own workloads.

## First 100 users in 30 days, without paid ads

- Days 1–5: finish the calculator's critical path, add a sample workload, publish a concise explanation of model downgrade, caching, batch, and routing assumptions, and ask 5 engineers for usability feedback.
- Days 6–10: publish one Show HN post with a working hosted URL, a short demo, and a clear statement that prices are estimates. Reply to every technical question with the exact formula or source link.
- Days 11–20: write two practical follow-ups using anonymized, consented examples: one about repeated-prefix caching and one about over-provisioned frontier models. Share them only in threads where they answer an existing question.
- Days 21–30: improve confusing fields from observed drop-off, add a public example report, and invite users with more than $1,000/month in estimated savings to request a Meterline capacity discussion.

A realistic funnel is 1,000 qualified visits, 250 completed workload analyses, 100 saved/shared reports, and 10 qualified calls. These are targets, not measured results.

## A channel only Meterline can use

Meterline can turn a completed report into a permission-based handoff to its own committed-capacity sales team. The product can identify workloads with large recurring spend and route only those users to a conversation about Meterline capacity, while keeping the free estimator useful to everyone else.

## Good week-one signals

The first week should optimize for completed analyses, not raw page views: 30–50 real workload submissions, at least 40% of visitors who start the form completing it, 5+ shared reports, and 3 conversations with engineers who pay LLM invoices. These targets should be revised using actual analytics. No acquisition campaign or customer interview is claimed as completed in this repository yet.
