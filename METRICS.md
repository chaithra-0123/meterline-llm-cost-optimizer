# Product Metrics

## North Star metric

The North Star should be **monthly verified optimization opportunities accepted for evaluation**. A report alone is not enough: it may contain incomplete token estimates or savings that a team cannot safely realize. Count an opportunity only when a user reviews a report, confirms that the workload inputs are plausible, and chooses to evaluate at least one proposed change. This measures useful intent while avoiding the misleading incentive to maximize speculative savings.

## Three input metrics

1. **Workload completion rate:** completed cost analyses divided by visitors who begin entering workload details. This identifies friction in model selection, token estimates, and the plain-English intake.
2. **Report review rate:** saved or shared reports divided by completed analyses. This indicates whether results are sufficiently clear and valuable to revisit.
3. **Evaluation intent rate:** users who select or request details about a recommendation divided by reviewed reports. This is a stronger signal than a generic CTA click.

## First instrumentation

Instrument page view, optimizer start, AI intake success/fallback, workload line added, calculation success/error, report created, share-link copied, lead submitted, and recommendation selected. Attach a random anonymous session ID and report ID; do not put email or company in analytics events. Track the pricing snapshot date and the assumptions used in each report so support can explain differences. Add basic latency and error-rate measurements for `/ai/intake`, `/workloads`, `/reports`, and `/leads`.

## Direction-change threshold

After 100 completed reports, if fewer than 5% of users express evaluation intent, interview users who completed the calculator and simplify or reposition the product before adding more features. If users consistently distrust model recommendations because tier evidence is weak, shift the product toward transparent cost visibility and customer-controlled what-if comparisons instead of automated “best model” claims. These are proposed thresholds; no production analytics have been collected yet.
