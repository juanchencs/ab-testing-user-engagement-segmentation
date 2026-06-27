# A/B Testing User Engagement Segmentation

This project analyzes an A/B test for an online student meal card top-up feature. It tests whether the new feature changes user engagement, measured by `pages_visited`, and shows how a browser-level data quality issue can hide the real treatment effect.

The project is designed as a practical product analytics portfolio case for data analyst, product analyst, experimentation analyst, and data scientist roles in Australia and major US tech markets such as California and Seattle.

## What This Project Does

- Loads a 100,000-row user-level A/B testing dataset.
- Engineers lifecycle and calendar features from raw dates.
- Checks randomization balance across control and experimental groups.
- Runs Welch's t-test and a 95% confidence interval on `pages_visited`.
- Segments results by browser, user lifecycle, and day of week.
- Detects a zero-engagement browser anomaly, removes the unreliable segment, and reruns the test.
- Converts the statistical result into a product recommendation.

## Highlights

**Experimental Design & Hypothesis Testing**  
Designed a full A/B test from scratch: defined H0/H1, split 100K users into control/experimental groups, and selected `pages_visited` as the primary engagement metric.

**Statistical Analysis: T-test + Confidence Interval**  
Applied Welch's t-test and 95% CI to validate significance; correctly interpreted `p = 0.577` as fail to reject H0 versus `p ~= 4e-08` as a strong signal after the data quality fix.

**Data Quality Investigation**  
Identified that one browser segment had `pages_visited = 0`, treated it as a data quality anomaly, removed it, and reran the experiment. That judgment changed the conclusion entirely.

**Segmentation Analysis**  
Segmented across browser, user lifecycle, and day of week; isolated the browser-level anomaly that was masking the true treatment effect.

**Feature Engineering**  
Created 3 derived features: `interval` as days since signup, `new_user` as a binary lifecycle flag, and `dayofweek` from raw date fields.

**Business Decision Communication**  
The recommendation is deliberately nuanced: the feature appears to work, but do not ship yet. Fix the browser issue first, rerun the experiment, then roll out if the result holds.

## Repository Structure

```text
.
├── data/
│   └── user_ab_testing.csv
├── docs/
│   ├── methodology.md
│   └── results_summary.md
├── src/
│   ├── __init__.py
│   └── analyze_ab_test.py
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## How To Use

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the analysis:

```bash
python3 src/analyze_ab_test.py --input data/user_ab_testing.csv
```

The script prints:

- Original aggregate A/B test result.
- Browser-level quality report.
- Detected zero-engagement browser anomaly.
- Cleaned A/B test result after removing the anomaly.
- Segmentation tables for browser, lifecycle, and day of week.

## Reproducibility Note

The source notebook documents the headline comparison as `p = 0.577` before the browser quality fix and `p ~= 2.38e-08` after removing the anomalous browser segment. If the CSV snapshot is refreshed, the script reports the current file recalculated values while still printing the documented notebook benchmark for comparison.

## Skills Reflected

- Python, pandas, NumPy, SciPy.
- Experimental design and hypothesis testing.
- Welch's t-test and confidence intervals.
- Data cleaning and anomaly investigation.
- Segmentation and product analytics.
- Business-facing communication of statistical results.

## Decision Summary

The initial aggregate test suggests no statistically significant engagement difference. Segmentation reveals that a browser instrumentation issue is suppressing the measured treatment effect. After removing the unreliable browser segment, the feature shows a statistically significant effect, so the best product decision is to fix the tracking issue, rerun the test, and then proceed with rollout if the signal remains stable.
