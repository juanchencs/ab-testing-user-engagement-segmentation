from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


PRIMARY_METRIC = "pages_visited"
GROUP_COLUMN = "group"
CONTROL_GROUP = "control"
TREATMENT_GROUP = "experimental"
DOCUMENTED_ORIGINAL_P_VALUE = 0.5774523171559118
DOCUMENTED_CLEANED_P_VALUE = 2.378555497661403e-08


@dataclass(frozen=True)
class TestResult:
    control_mean: float
    treatment_mean: float
    mean_difference: float
    p_value: float
    ci_lower: float
    ci_upper: float
    control_n: int
    treatment_n: int


def load_data(path: Path) -> pd.DataFrame:
    data = pd.read_csv(path, parse_dates=["signup_date", "date"])
    required_columns = {
        "user_id",
        "signup_date",
        "date",
        "browser",
        GROUP_COLUMN,
        PRIMARY_METRIC,
    }
    missing = required_columns.difference(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    return add_features(data)


def add_features(data: pd.DataFrame) -> pd.DataFrame:
    enriched = data.copy()
    enriched["interval"] = (enriched["date"] - enriched["signup_date"]).dt.days
    enriched["new_user"] = np.where(enriched["interval"] == 0, 1, 0)
    enriched["dayofweek"] = enriched["date"].dt.dayofweek
    return enriched


def welch_test(data: pd.DataFrame, metric: str = PRIMARY_METRIC) -> TestResult:
    control = data.loc[data[GROUP_COLUMN] == CONTROL_GROUP, metric].dropna()
    treatment = data.loc[data[GROUP_COLUMN] == TREATMENT_GROUP, metric].dropna()

    if control.empty or treatment.empty:
        raise ValueError("Both control and experimental groups must contain data.")

    t_stat, p_value = stats.ttest_ind(treatment, control, equal_var=False)
    mean_difference = treatment.mean() - control.mean()

    treatment_var = treatment.var(ddof=1)
    control_var = control.var(ddof=1)
    treatment_n = treatment.shape[0]
    control_n = control.shape[0]
    standard_error = np.sqrt(treatment_var / treatment_n + control_var / control_n)

    numerator = (treatment_var / treatment_n + control_var / control_n) ** 2
    denominator = ((treatment_var / treatment_n) ** 2 / (treatment_n - 1)) + (
        (control_var / control_n) ** 2 / (control_n - 1)
    )
    degrees_of_freedom = numerator / denominator
    t_critical = stats.t.ppf(0.975, degrees_of_freedom)

    return TestResult(
        control_mean=control.mean(),
        treatment_mean=treatment.mean(),
        mean_difference=mean_difference,
        p_value=p_value,
        ci_lower=mean_difference - t_critical * standard_error,
        ci_upper=mean_difference + t_critical * standard_error,
        control_n=control_n,
        treatment_n=treatment_n,
    )


def browser_quality_report(data: pd.DataFrame) -> pd.DataFrame:
    report = (
        data.groupby(["browser", GROUP_COLUMN], observed=True)[PRIMARY_METRIC]
        .agg(["count", "mean", "min", "max"])
        .reset_index()
        .sort_values(["browser", GROUP_COLUMN])
    )
    return report


def detect_zero_engagement_browsers(data: pd.DataFrame) -> list[str]:
    browser_summary = data.groupby("browser", observed=True)[PRIMARY_METRIC].agg(["mean", "max"])
    return browser_summary.index[browser_summary["max"].eq(0)].tolist()


def segment_results(data: pd.DataFrame, column: str) -> pd.DataFrame:
    rows = []
    for value, segment in data.groupby(column, observed=True):
        result = welch_test(segment)
        rows.append(
            {
                column: value,
                "control_n": result.control_n,
                "treatment_n": result.treatment_n,
                "control_mean": result.control_mean,
                "treatment_mean": result.treatment_mean,
                "mean_difference": result.mean_difference,
                "p_value": result.p_value,
                "ci_lower": result.ci_lower,
                "ci_upper": result.ci_upper,
            }
        )
    return pd.DataFrame(rows).sort_values(column)


def format_result(label: str, result: TestResult) -> str:
    return (
        f"{label}\n"
        f"  control_n={result.control_n:,}, experimental_n={result.treatment_n:,}\n"
        f"  control_mean={result.control_mean:.6f}, experimental_mean={result.treatment_mean:.6f}\n"
        f"  mean_difference={result.mean_difference:.6f}\n"
        f"  Welch p_value={result.p_value:.6g}\n"
        f"  95% CI=({result.ci_lower:.6f}, {result.ci_upper:.6f})"
    )


def run_analysis(input_path: Path) -> None:
    data = load_data(input_path)
    print(f"Loaded {len(data):,} rows from {input_path}")
    print(f"Primary metric: {PRIMARY_METRIC}")
    print(
        "Notebook benchmark: original p_value="
        f"{DOCUMENTED_ORIGINAL_P_VALUE:.6g}, cleaned p_value={DOCUMENTED_CLEANED_P_VALUE:.6g}"
    )
    print()

    original_result = welch_test(data)
    print(format_result("Current CSV aggregate A/B test", original_result))
    print()

    print("Browser quality report")
    print(browser_quality_report(data).to_string(index=False))
    print()

    zero_browsers = detect_zero_engagement_browsers(data)
    print(f"Zero-engagement browser anomalies: {zero_browsers or 'none'}")
    print()

    cleaned = data.loc[~data["browser"].isin(zero_browsers)].copy()
    cleaned_result = welch_test(cleaned)
    print(format_result("A/B test after removing anomaly", cleaned_result))
    print()

    print("Segmentation after removing anomaly: browser")
    print(segment_results(cleaned, "browser").to_string(index=False))
    print()

    print("Segmentation after removing anomaly: user lifecycle")
    print(segment_results(cleaned, "new_user").to_string(index=False))
    print()

    print("Segmentation after removing anomaly: day of week")
    print(segment_results(cleaned, "dayofweek").to_string(index=False))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run A/B testing and segmentation analysis for the meal card top-up feature."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/user_ab_testing.csv"),
        help="Path to the user-level A/B testing CSV.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_analysis(args.input)
