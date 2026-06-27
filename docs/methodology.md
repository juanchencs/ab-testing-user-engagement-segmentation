# Methodology

## Project Name

A/B Testing User Engagement Segmentation

This name is aligned with analytics and data science job descriptions that commonly ask for experimentation, hypothesis testing, Python, SQL-style data thinking, segmentation, product metrics, data quality checks, and business communication.

## Experiment Setup

The project evaluates whether an online student meal card top-up feature changes user engagement. The primary metric is `pages_visited`.

- Null hypothesis: the experimental group has the same average `pages_visited` as the control group.
- Alternative hypothesis: the experimental group has a different average `pages_visited` from the control group.
- Unit of analysis: one user-level observation.
- Test population: 100,000 users assigned to control or experimental groups.
- Statistical method: Welch's two-sample t-test, selected because it does not assume equal variance between groups.

## Feature Engineering

The raw date fields are converted into three derived features:

- `interval`: days between signup date and experiment date.
- `new_user`: binary flag where users with `interval == 0` are marked as new.
- `dayofweek`: day of week extracted from the experiment date.

## Quality Investigation

The aggregate result fails to reject the null hypothesis, but browser-level segmentation reveals a browser anomaly: one browser segment has zero `pages_visited`. The analysis removes that unreliable segment and reruns the experiment to avoid letting instrumentation failure mask the product signal.

## Decision Framing

The cleaned result indicates a statistically meaningful engagement difference, but the recommended business decision is not an immediate full launch. The feature should be held until the browser instrumentation issue is fixed, then the test should be rerun before rollout.
