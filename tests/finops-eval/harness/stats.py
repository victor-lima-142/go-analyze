"""Classification and confidence intervals for experiment results."""
import math
import statistics
from decimal import Decimal, ROUND_HALF_UP


def classify_run(label: str, notified: bool, status: str = "valid") -> str:
    if status != "valid":
        return status
    if label == "positive":
        return "TP" if notified else "FN"
    return "FP" if notified else "TN"


def wilson95(successes: int, total: int):
    if total == 0:
        return None, None
    z = 1.959963984540054
    p = successes / total
    den = 1 + z * z / total
    center = (p + z * z / (2 * total)) / den
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * total)) / total) / den
    return round(max(0, center - half), 4), round(min(1, center + half), 4)


def aggregate_scenario(name: str, label: str, runs: list) -> dict:
    valid = [r for r in runs if r.get("status") == "valid"]
    counts = confusion_matrix(valid, label)
    positives = counts["TP"] + counts["FN"]
    negatives = counts["FP"] + counts["TN"]
    rate_n = positives if label == "positive" else negatives
    successes = counts["TP"] if label == "positive" else counts["FP"]
    low, high = wilson95(successes, rate_n)
    return {
        "scenario": name, "label": label, **counts,
        "runs": len(runs), "valid_runs": len(valid),
        "invalid_runs": sum(r.get("status") == "invalid" for r in runs),
        "error_runs": sum(r.get("status") == "error" for r in runs),
        "detection_rate": round(counts["TP"] / positives, 4) if positives else None,
        "false_positive_rate": round(counts["FP"] / negatives, 4) if negatives else None,
        "rate_wilson95_low": low, "rate_wilson95_high": high,
    }


def round4_go(value):
    scaled = float(value) * 10000
    if not math.isfinite(scaled):
        return scaled
    return float(Decimal.from_float(scaled).to_integral_value(rounding=ROUND_HALF_UP)) / 10000


def compute_waste_ratio(requested, used):
    if requested <= 0:
        return 0.0
    return round4_go(min(1.0, max(0.0, (requested - used) / requested)))


def evaluate_sustained_series(samples, threshold, required_seconds=300, max_gap_seconds=60,
                              cooldown_seconds=1800, *, timestamp_units_per_second=1):
    required_duration = required_seconds * timestamp_units_per_second
    max_gap = max_gap_seconds * timestamp_units_per_second
    cooldown = cooldown_seconds * timestamp_units_per_second
    first_above = last_observed = last_notified = None
    notifications = []
    longest = 0
    for timestamp, value in samples:
        if (first_above is not None and max_gap > 0 and timestamp - last_observed > max_gap):
            first_above = None
        last_observed = timestamp
        if not value > threshold:
            first_above = None
            continue
        if first_above is None:
            first_above = timestamp
            continue
        sustained = timestamp - first_above
        longest = max(longest, sustained)
        if sustained < required_duration:
            continue
        if last_notified is not None and timestamp - last_notified < cooldown:
            continue
        last_notified = timestamp
        notifications.append(timestamp / timestamp_units_per_second)
    return {"notifications": notifications, "max_sustained_seconds": longest / timestamp_units_per_second,
            "label": "positive" if notifications else "negative"}


def as_bool(value):
    return str(value).lower() in ("true", "1")


def confusion_matrix(runs, fallback_label=None):
    counts = dict.fromkeys(("TP", "FN", "FP", "TN"), 0)
    for run in runs:
        label = run.get("ground_truth_label") or run.get("planned_label") or run.get("label") or fallback_label
        if run.get("status", "valid") == "valid" and label in ("positive", "negative"):
            counts[classify_run(label, as_bool(run.get("notified")))] += 1
    return counts


def proportion(numerator, denominator):
    return numerator / denominator if denominator else None


def precision(counts):
    return proportion(counts["TP"], counts["TP"] + counts["FP"])


def recall(counts):
    return proportion(counts["TP"], counts["TP"] + counts["FN"])


def f1_score(counts):
    return proportion(2 * counts["TP"], 2 * counts["TP"] + counts["FP"] + counts["FN"])


def fpr(counts):
    return proportion(counts["FP"], counts["FP"] + counts["TN"])


def descriptive_stats(values):
    values = list(values)
    if not values:
        return dict.fromkeys(("mean", "std", "median", "iqr", "min", "max"))
    q1, _, q3 = statistics.quantiles(values, method="inclusive")
    return {"mean": statistics.mean(values), "std": statistics.stdev(values) if len(values) > 1 else None,
            "median": statistics.median(values), "iqr": q3 - q1, "min": min(values), "max": max(values)}
