"""Replay FinOps evidence and export validation, statistics, and figures."""

import argparse
import csv
import json
import math
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter

from harness import collect, config, stats

THRESHOLDS = (0.30, 0.40, 0.50, 0.60, 0.70)
MICROSECONDS_PER_SECOND = 1_000_000
MEASURES = {
    "W": "indicator_value",
    "cpu_cost_usd": "cpu_cost_usd",
    "memory_cost_usd": "memory_cost_usd",
    "total_cost_usd": "total_cost_usd",
    "error_percent": "error_percent",
    "detection_latency_seconds": "detection_latency_seconds",
}


@dataclass
class RunEvidence:
    record: dict
    stem: str
    consolidated: list
    raw: list
    simulated: list


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def number(value):
    if value in (None, "", "None"):
        return None
    value = float(value)
    return value if math.isfinite(value) else None


def epoch(value):
    return datetime.fromisoformat(value).timestamp()


def consolidated_points(evidence, indicator, end=None, archived_timestamps=None):
    resource = indicator.split("_", 1)[0]
    request, used = (("cpu_requested_cores", "cpu_used_cores") if resource == "cpu"
                     else ("memory_requested_bytes", "memory_used_bytes"))
    details = evidence.get("workload_details", {})
    item = evidence.get("classification_item") or evidence.get("indicator_item") or {}
    keys = ("namespace", "pod", "container")
    workload = tuple(details.get(key) or item.get(key) for key in keys)
    saved_timestamps = evidence.get("consolidation_saved_timestamps", archived_timestamps or {})
    points = []
    for entry in evidence.get("consolidated", {}).get("content", []):
        for candidate in entry.get("items") or []:
            if tuple(candidate.get(key) for key in keys) != workload:
                continue
            value = number(candidate.get(indicator))
            if value is not None:
                timestamp = epoch(entry.get("timestamp") or entry["end_time"])
                saved = saved_timestamps.get(str(entry.get("id")))
                if saved is not None:
                    saved_timestamp = epoch(saved)
                    if math.floor(timestamp) == math.floor(saved_timestamp):
                        timestamp = saved_timestamp
                if end is None or timestamp <= end:
                    points.append((timestamp, number(candidate.get(request)), number(candidate.get(used)),
                                   stats.round4_go(value)))
            break
    return sorted(points, key=lambda point: point[0])


def raw_points(path, resource):
    points = []
    for row in read_csv(path):
        requested = number(row[f"{resource}_request"])
        used = number(row[f"{resource}_used"])
        if requested is not None and used is not None:
            points.append((epoch(row["timestamp"]), requested, used, stats.compute_waste_ratio(requested, used)))
    return sorted(points, key=lambda point: point[0])


def sliding_consolidation(raw, start, end, interval=30, window=120):
    active = deque()
    remaining = iter(raw)
    upcoming = next(remaining, None)
    cycle = start + interval
    while cycle <= end:
        while upcoming is not None and upcoming[0] <= cycle:
            active.append(upcoming)
            upcoming = next(remaining, None)
        while active and active[0][0] < cycle - window:
            active.popleft()
        if active:
            requested = sum(point[1] for point in active) / len(active)
            used = sum(point[2] for point in active) / len(active)
            waste = stats.compute_waste_ratio(requested, used)
            yield cycle, requested, used, waste
        cycle += interval


def load_evidence(results_dir):
    runs = []
    archived_log = results_dir / "logs" / "replay-timing.log"
    archived_timestamps = (collect.parse_consolidation_saved_timestamps(archived_log.read_text(encoding="utf-8"))
                           if archived_log.exists() else {})
    for record in read_csv(results_dir / "per_run.csv"):
        record["group"] = record.get("group") or "baseline"
        stem = f'{record["scenario"]}-{int(record["run"]):02d}'
        evidence_path = results_dir / "evidence" / f"{stem}.json"
        raw_path = results_dir / "timeseries" / f"{stem}.csv"
        consolidated = []
        raw = []
        simulated = []
        measurement_end = record.get("measurement_end_utc")
        if evidence_path.exists():
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            consolidated = consolidated_points(evidence, record["indicator"],
                                               epoch(measurement_end) if measurement_end else None,
                                               archived_timestamps)
        if raw_path.exists():
            raw = raw_points(raw_path, record["indicator"].split("_", 1)[0])
        if raw:
            start = epoch(record["measurement_start_utc"]) if record.get("measurement_start_utc") else raw[0][0]
            end = epoch(measurement_end) if measurement_end else raw[-1][0]
            simulated = list(sliding_consolidation(raw, start, end))
        runs.append(RunEvidence(record, stem, consolidated, raw, simulated))
    return runs


def replay(points, threshold):
    samples = ((round(point[0] * MICROSECONDS_PER_SECOND), point[3]) for point in points)
    return stats.evaluate_sustained_series(samples, threshold, timestamp_units_per_second=MICROSECONDS_PER_SECOND)


def check_agreement(runs):
    agreement = 0
    for run in runs:
        actual = stats.as_bool(run.record["notified"])
        if not run.consolidated:
            print(f"{run.stem} has no consolidated target samples (actual notified={actual})")
            continue
        simulation = replay(run.consolidated, 0.50)
        predicted = bool(simulation["notifications"])
        if predicted == actual:
            agreement += 1
        else:
            print(f'{run.stem} replay={predicted}, actual={actual}, '
                  f'max sustained={simulation["max_sustained_seconds"]:.6f}s, '
                  f'detected_at={run.record.get("detected_at")}')
    proportion = stats.proportion(agreement, len(runs))
    print(f"Consolidated replay at 0.50: {agreement}/{len(runs)} = {(proportion or 0):.2%}")
    return agreement


def classification_metrics(counts):
    return {"Precision": stats.precision(counts), "Recall": stats.recall(counts),
            "F1": stats.f1_score(counts), "FPR": stats.fpr(counts)}


def reference_label(run, threshold):
    if run.raw:
        return replay(run.raw, threshold)["label"]
    if threshold == 0.50 and run.record.get("ground_truth_label"):
        return run.record["ground_truth_label"]
    if not run.record.get("measurement_start_utc"):
        return run.record.get("planned_label") or run.record.get("label")
    return None


def sensitivity(runs, series):
    rows = []
    for threshold in THRESHOLDS:
        predictions = []
        notification_count = instability = boundary_runs = raw_references = planned_references = 0
        for run in runs:
            points = getattr(run, series)
            label = reference_label(run, threshold)
            if not points or not label:
                continue
            notifications = replay(points, threshold)["notifications"]
            predictions.append({"ground_truth_label": label, "notified": bool(notifications)})
            notification_count += len(notifications)
            raw_references += bool(run.raw)
            planned_references += not run.raw and not run.record.get("ground_truth_label")
            if run.record["group"] == "boundary":
                states = {point[3] > threshold for point in points}
                boundary_runs += 1
                instability += len(states) == 2
        counts = stats.confusion_matrix(predictions)
        rows.append({"threshold": threshold, **counts, **classification_metrics(counts),
                     "notifications": notification_count,
                     "boundary_instability_rate": stats.proportion(instability, boundary_runs),
                     "boundary_runs": boundary_runs, "raw_references": raw_references,
                     "planned_references": planned_references})
    return rows


def metric_rows(runs):
    buckets = {("global", "all"): runs}
    for run in runs:
        for scope in ("group", "scenario"):
            buckets.setdefault((scope, run.record[scope]), []).append(run)
    confusion = []
    descriptions = []
    for (scope, name), subset in buckets.items():
        labels = [{"ground_truth_label": reference_label(run, 0.50), "notified": run.record["notified"]}
                  for run in subset]
        counts = stats.confusion_matrix(labels)
        tp, fn, fp, tn = (counts[key] for key in ("TP", "FN", "FP", "TN"))
        row = {"scope": scope, "name": name, "valid_runs": len(subset), "classified_runs": sum(counts.values()),
               **counts, **classification_metrics(counts)}
        for metric, successes, total in (("Precision", tp, tp + fp), ("Recall", tp, tp + fn), ("FPR", fp, fp + tn)):
            low, high = stats.wilson95(successes, total)
            row[f"{metric}_wilson95_low"] = low
            row[f"{metric}_wilson95_high"] = high
        confusion.append(row)
        for name_in_table, field in MEASURES.items():
            values = [value for run in subset if (value := number(run.record.get(field))) is not None]
            descriptions.append({"scope": scope, "name": name, "metric": name_in_table,
                                 "n": len(values), **stats.descriptive_stats(values)})
    return confusion, descriptions


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def display(value):
    if value is None:
        return "—"
    return f"{value:.4f}" if isinstance(value, float) else str(value)


def markdown_table(rows):
    fields = list(rows[0])
    matrix = [fields, ["---"] * len(fields)]
    matrix.extend([display(row[field]) for field in fields] for row in rows)
    return "\n".join("| " + " | ".join(row) + " |" for row in matrix)


def decimal_comma(value, _position):
    return f"{value:g}".replace(".", ",")


def save_figure(fig, directory, name):
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            if isinstance(axis.get_major_formatter(), matplotlib.ticker.ScalarFormatter):
                axis.set_major_formatter(FuncFormatter(decimal_comma))
    for suffix in ("png", "svg"):
        fig.savefig(directory / f"{name}.{suffix}", dpi=300)
    plt.close(fig)


def plot_representative(runs, directory):
    representatives = {}
    for run in runs:
        if run.raw or run.consolidated:
            key = run.record["scenario"]
            rank = (bool(run.raw), bool(run.record.get("detected_at")), -int(run.record["run"]))
            if key not in representatives or rank > representatives[key][0]:
                representatives[key] = rank, run

    for _, run in representatives.values():
        points = run.raw or run.consolidated
        start = points[0][0]
        memory = run.record["indicator"].startswith("mem")
        scale = 1024 ** 2 if memory else 1
        timeline = (np.asarray([point[0] for point in points]) - start) / 60
        fig, (usage, waste) = plt.subplots(2, 1, sharex=True, figsize=(8, 5), layout="constrained")
        for index, label in ((1, "Solicitado"), (2, "Uso observado")):
            values = [point[index] / scale if point[index] is not None else np.nan for point in points]
            usage.plot(timeline, values, label=label)
        usage.set_title(f"Série representativa · {run.record['scenario']}")
        usage.set_ylabel("Memória (MiB)" if memory else "CPU (núcleos)")
        usage.legend()
        waste.plot(timeline, [point[3] for point in points],
                   label="Desperdício bruto" if run.raw else "Desperdício consolidado")
        if run.raw and run.consolidated:
            waste.plot([(point[0] - start) / 60 for point in run.consolidated],
                       [point[3] for point in run.consolidated], label="Desperdício consolidado", alpha=0.7)
        waste.axhline(0.50, color="gray", linestyle="--", label="Limiar (0,50)")
        if run.record.get("detected_at"):
            detected = (epoch(run.record["detected_at"]) - start) / 60
            usage.axvline(detected, color="purple", linestyle=":")
            waste.axvline(detected, color="purple", linestyle=":", label="Notificação observada")
        waste.set(xlabel="Tempo desde a primeira amostra (min)", ylabel="Razão de desperdício W")
        waste.legend()
        save_figure(fig, directory, f"timeseries_{run.record['scenario']}")


def plot_boxplots(runs, directory):
    names = sorted({run.record["scenario"] for run in runs})
    charts = (("indicator_value", "Desperdício por cenário", "Razão de desperdício W", "box_waste"),
              ("total_cost_usd", "Custo projetado por cenário", "Custo projetado (US$/mês)", "box_cost"),
              ("detection_latency_seconds", "Latência adicional por cenário", "Latência adicional (s)", "box_latency"))
    for field, title, ylabel, filename in charts:
        values = {name: [] for name in names}
        for run in runs:
            value = number(run.record.get(field))
            if value is not None:
                values[run.record["scenario"]].append(value)
        fig, ax = plt.subplots(figsize=(max(7, len(names) * 0.75), 5), layout="constrained")
        if names:
            ax.boxplot([values[name] or [np.nan] for name in names], tick_labels=names)
            ax.tick_params(axis="x", labelrotation=30)
        ax.set(title=title, xlabel="Cenário", ylabel=ylabel)
        save_figure(fig, directory, filename)


def plot_sensitivity(rows, directory):
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    notifications = ax.twinx()
    thresholds = [row["threshold"] for row in rows]
    for key, label in (("Precision", "Precisão"), ("Recall", "Recall"), ("F1", "F1-score")):
        ax.plot(thresholds, [row[key] for row in rows], marker="o", label=label)
    notifications.plot(thresholds, [row["notifications"] for row in rows], marker="s",
                       linestyle="--", color="black", label="Notificações")
    ax.set(title="Sensibilidade ao limiar de desperdício", xlabel="Limiar", ylabel="Métrica", ylim=(-0.03, 1.05))
    ax.set_xticks(thresholds, [f"{threshold:.2f}".replace(".", ",") for threshold in thresholds])
    notifications.set_ylabel("Número de notificações")
    handles, labels = ax.get_legend_handles_labels()
    more_handles, more_labels = notifications.get_legend_handles_labels()
    ax.legend(handles + more_handles, labels + more_labels, loc="lower center")
    save_figure(fig, directory, "threshold_sensitivity")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", type=Path, default=config.ROOT / "results")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    runs = load_evidence(args.results_dir)
    agreement = check_agreement(runs)
    valid = [run for run in runs if run.record["status"] == "valid"]
    primary = sensitivity(valid, "consolidated")
    confusion, descriptions = metric_rows(valid)
    figures_dir = args.output_dir / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)
    tables = [
        ("Sensibilidade por limiar", "threshold_sensitivity", primary),
        ("Matriz de confusão e intervalos de Wilson de 95%", "classification_metrics", confusion),
        ("Estatísticas descritivas", "descriptive_stats", descriptions),
    ]
    if any(run.raw for run in valid):
        tables.insert(1, ("Sensibilidade da simulação com dados brutos", "raw_threshold_sensitivity",
                          sensitivity([run for run in valid if run.raw], "simulated")))
    summary = [
        "# Análise da avaliação FinOps", "", "## Validação do replay", "",
        f"Consolidated replay at 0.50 agreed with recorded notifications on {agreement}/{len(runs)} runs.",
        "",
        "Metrics use operationally valid runs. Legacy runs use planned labels as a proxy because raw Prometheus "
        "samples are unavailable. For raw data, the reference is recalculated independently at each threshold.",
        "",
        "Boundary instability is the share of boundary runs with observations on both sides of the strict "
        "comparison. A dash indicates an undefined rate or unavailable statistic. Standard deviation is sampled.",
        "",
        "Raw simulation starts 30 s after the measurement begins and uses a trailing 120 s window of available "
        "samples. Recorded consolidation times and notification polls can have a different phase.",
    ]
    for title, filename, rows in tables:
        write_csv(args.output_dir / f"{filename}.csv", rows)
        summary.extend(("", f"## {title}", "", markdown_table(rows)))
    (args.output_dir / "summary_tables.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    plot_representative(valid, figures_dir)
    plot_boxplots(valid, figures_dir)
    plot_sensitivity(primary, figures_dir)
    return 0 if runs and agreement == len(runs) else 1


if __name__ == "__main__":
    raise SystemExit(main())
