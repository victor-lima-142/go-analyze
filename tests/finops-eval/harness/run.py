"""Reproducible, resumable Kubernetes experiment runner."""
import argparse
import csv
import json
import math
import os
import platform
import random
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from . import collect, config, deploy, reset, stats

ROOT = config.ROOT
RESULTS = ROOT / "results"
PER_RUN_FIELDS = [
    "scenario", "label", "planned_label", "group", "expected_behavior", "indicator",
    "run", "status", "classification", "notified", "ground_truth_label", "gt_max_sustained_seconds",
    "ratio_matches_plan", "cost_positive_check", "sum_ok",
    "cross_notification", "indicator_value", "cpu_cost_usd", "memory_cost_usd", "total_cost_usd",
    "measurement_start_utc", "measurement_end_utc", "detected_at",
    "observed_sustained_at_detection", "observed_sustained_final",
    "detection_latency_seconds", "scrapes_count", "consolidations_count",
    "audited_scrapes_count", "skipped_scrapes_count", "audit_reported_usd", "audit_recalculated_usd",
    "error_percent", "within_tolerance", "started_at", "timestamp", "error",
]
TIMESERIES_FIELDS = ["timestamp", "cpu_request", "cpu_used", "cpu_w_raw",
                     "mem_request", "mem_used", "mem_w_raw"]
SUMMARY_FIELDS = ["scenario", "label", "runs", "valid_runs", "invalid_runs", "error_runs",
                  "TP", "FN", "FP", "TN", "detection_rate", "false_positive_rate",
                  "rate_wilson95_low", "rate_wilson95_high"]


def log(message):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}", flush=True)


def validate(cfg):
    exp = cfg["experiment"]
    minimum = exp["window_seconds"] + exp["sustained_duration_seconds"] + exp["margin_seconds"]
    if exp["sustained_duration_seconds"] != 300:
        raise ValueError("sustained_duration_seconds must be 300 for this campaign")
    if not cfg.get("scenarios"):
        raise ValueError("at least one scenario is required")
    for scenario in cfg["scenarios"]:
        if scenario.get("maturation_seconds", exp["maturation_seconds"]) <= minimum:
            raise ValueError(f"maturation_seconds must be greater than window+sustained+margin ({minimum})")
        if scenario.get("repetitions", exp.get("repetitions", 1)) < 1:
            raise ValueError("repetitions must be positive")


def planned_label(scenario):
    return scenario.get("planned_label") or scenario["label"]


def randomized_schedule(scenarios, repetitions, seed):
    counts = [scenario.get("repetitions", repetitions) for scenario in scenarios]
    schedule = [(scenario, run) for run in range(1, max(counts, default=0) + 1)
                for scenario, count in zip(scenarios, counts) if run <= count]
    random.Random(seed).shuffle(schedule)
    return schedule


def notification_snapshot(metrics_url, metric):
    text = config.http_get_text(metrics_url)
    result = {}
    for line in text.splitlines():
        if not line.startswith(metric + "{"):
            continue
        match = re.match(r'[^\{]+\{([^}]*)\}\s+([0-9eE.+-]+)$', line)
        if not match:
            continue
        labels = dict(re.findall(r'(\w+)="((?:\\.|[^"])*)"', match.group(1)))
        key = tuple(labels.get(k, "") for k in ("indicator", "scope", "namespace", "pod", "container"))
        result[key] = float(match.group(2))
    return result


def wait_for_series(exp, scenario, timeout=180):
    query = (f'kube_pod_container_resource_requests{{namespace="{exp["namespace"]}",'
             f'pod="{scenario["pod"]}",container="{scenario["container"]}"}}')
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if collect.prometheus_query(exp["prometheus_base_url"], query):
            return
        time.sleep(5)
    raise TimeoutError(f"Prometheus series not available after {timeout}s: {scenario['pod']}")


def collect_raw_series(exp, scenario, start, end):
    selector = (f'namespace="{exp["namespace"]}",pod="{scenario["pod"]}",'
                f'container="{scenario["container"]}"')
    queries = {
        "cpu_request": f'kube_pod_container_resource_requests{{{selector},resource="cpu"}}',
        "mem_request": f'kube_pod_container_resource_requests{{{selector},resource="memory"}}',
        "cpu_used": f'rate(container_cpu_usage_seconds_total{{{selector}}}[5m])',
        "mem_used": f'container_memory_working_set_bytes{{{selector}}}',
    }
    return {key: collect.prometheus_query_range(exp["prometheus_base_url"], query, start, end)
            for key, query in queries.items()}


def align_raw_series(raw_series):
    aligned = {}
    for column, series in raw_series.items():
        for stream in series:
            for timestamp, sample in stream.get("values", []):
                value = float(sample)
                if not math.isfinite(value):
                    continue
                row = aligned.setdefault(float(timestamp), {})
                if column in row and row[column] != value:
                    raise ValueError(f"Conflicting Prometheus samples for {column} at {timestamp}")
                row[column] = value
    for timestamp, row in sorted(aligned.items()):
        row["timestamp"] = datetime.fromtimestamp(timestamp, timezone.utc).isoformat()
        for resource in ("cpu", "mem"):
            request = row.get(f"{resource}_request")
            used = row.get(f"{resource}_used")
            if request is not None and used is not None:
                row[f"{resource}_w_raw"] = stats.compute_waste_ratio(request, used)
        yield row


def operational_status(item, consolidations_count, audit, details, target_samples):
    valid = (item is not None and consolidations_count > 0 and audit.get("conclusive") is True
             and audit.get("audited_scrapes_count", 0) > 0 and details.get("current") is not None
             and bool(target_samples))
    return "valid" if valid else "invalid"


def run_one(exp, scenario, run_idx, token, results_dir=None):
    results_dir = RESULTS if results_dir is None else results_dir
    base, ns = exp["analyzer_base_url"], exp["namespace"]
    metrics_url = f"{base}/metrics"
    labels = (scenario["indicator"], ns, scenario["pod"], scenario["container"])
    started_at = datetime.now(timezone.utc).isoformat()
    deployed = False
    try:
        reset.reset_experiment(base, token)
        deploy.wait_namespace_empty(ns)
        time.sleep(exp["settle_seconds"])
        before_all = notification_snapshot(metrics_url, exp["notification_metric"])
        before = collect.read_notification_counter(metrics_url, exp["notification_metric"], *labels)
        deploy.apply_scenario(scenario["manifest"])
        deployed = True
        deploy.wait_pod_ready(ns, scenario["pod"])
        wait_for_series(exp, scenario)

        measurement_start = datetime.now(timezone.utc)
        detected_at = observed_at_detection = None
        deadline = time.monotonic() + scenario.get("maturation_seconds", exp["maturation_seconds"])
        while time.monotonic() < deadline:
            now = collect.read_notification_counter(metrics_url, exp["notification_metric"], *labels)
            if now > before and detected_at is None:
                detected_at = datetime.now(timezone.utc).isoformat()
                observed_at_detection = collect.read_sustained_duration(metrics_url, *labels)
            time.sleep(min(exp["polling_seconds"], max(0, deadline - time.monotonic())))
        measurement_end = datetime.now(timezone.utc)
        after = collect.read_notification_counter(metrics_url, exp["notification_metric"], *labels)
        if after > before and detected_at is None:
            detected_at = datetime.now(timezone.utc).isoformat()
            observed_at_detection = collect.read_sustained_duration(metrics_url, *labels)
        observed = collect.read_sustained_duration(metrics_url, *labels)
        after_all = notification_snapshot(metrics_url, exp["notification_metric"])
        consolidated = collect.read_consolidated(base)
        consolidation_saved_timestamps = collect.read_consolidation_saved_timestamps(started_at)

        raw_series = collect_raw_series(exp, scenario, measurement_start.timestamp(), measurement_end.timestamp())
        aligned = list(align_raw_series(raw_series))
        target = f'{scenario["indicator"].split("_", 1)[0]}_w_raw'
        target_samples = [(datetime.fromisoformat(row["timestamp"]).timestamp(), row[target])
                          for row in aligned if target in row]
        ground_truth = stats.evaluate_sustained_series(target_samples, 0.5)
        ground_truth_label = ground_truth["label"] if target_samples else None

        live_item = collect.read_indicator(base, ns, scenario["pod"], scenario["container"], exp["window"])
        audit = collect.audit_cost(base)
        consolidated_item = None
        for consolidation in consolidated.get("content", []):
            for candidate in consolidation.get("items", []) or []:
                if (candidate.get("namespace"), candidate.get("pod"), candidate.get("container")) == (ns, scenario["pod"], scenario["container"]):
                    consolidated_item = candidate
                    break
            if consolidated_item is not None:
                break
        item = consolidated_item or live_item
        details = collect.read_workload_details(base, ns, scenario["pod"], scenario["container"], exp["window"])
        notified = detected_at is not None
        expected_key = (scenario["indicator"], "workload", ns, scenario["pod"], scenario["container"])
        cross = any(value > before_all.get(key, 0) for key, value in after_all.items()
                    if key[1] == "workload" and key != expected_key)
        ratio = item.get(scenario["indicator"]) if item else None
        cpu_cost = item.get("cpu_projected_monthly_waste_usd") if item else None
        memory_cost = item.get("memory_projected_monthly_waste_usd") if item else None
        total_cost = item.get("projected_monthly_waste_usd") if item else None
        sum_ok = (all(cost is not None for cost in (cpu_cost, memory_cost, total_cost))
                  and abs((cpu_cost + memory_cost) - total_cost) <= 0.0001)
        label = planned_label(scenario)
        ratio_ok = ratio is not None and ((ratio > 0.5) == (label == "positive"))
        target_cost = memory_cost if scenario["indicator"].startswith("mem") else cpu_cost
        cost_ok = label != "positive" or (target_cost is not None and target_cost > 0)
        consolidations_count = consolidated.get("totalItems", 0)
        status = operational_status(item, consolidations_count, audit, details, target_samples)
        rec = {
            "scenario": scenario["name"], "label": label, "planned_label": label,
            "group": scenario.get("group", "baseline"), "expected_behavior": scenario.get("expected_behavior"),
            "indicator": scenario["indicator"], "run": run_idx, "status": status,
            "notified": notified, "cross_notification": cross, "ground_truth_label": ground_truth_label,
            "gt_max_sustained_seconds": ground_truth["max_sustained_seconds"] if target_samples else None,
            "ratio_matches_plan": ratio_ok, "cost_positive_check": cost_ok, "sum_ok": sum_ok,
            "indicator_value": ratio, "cpu_cost_usd": cpu_cost, "memory_cost_usd": memory_cost,
            "total_cost_usd": total_cost, "detected_at": detected_at,
            "measurement_start_utc": measurement_start.isoformat(),
            "measurement_end_utc": measurement_end.isoformat(),
            "observed_sustained_at_detection": observed_at_detection, "observed_sustained_final": observed,
            "detection_latency_seconds": (
                max(0.0, observed_at_detection - exp["sustained_duration_seconds"]) if notified else None
            ),
            "scrapes_count": audit.get("scrapes_count"), "consolidations_count": consolidations_count,
            "audited_scrapes_count": audit.get("audited_scrapes_count"),
            "skipped_scrapes_count": audit.get("skipped_scrapes_count"),
            "audit_reported_usd": audit.get("reported_projected_monthly_waste_usd"),
            "audit_recalculated_usd": audit.get("recalculated_projected_monthly_waste_usd"),
            "error_percent": audit.get("error_percent"), "within_tolerance": audit.get("within_10pct_tolerance") is True,
            "started_at": started_at, "timestamp": datetime.now(timezone.utc).isoformat(), "error": "",
        }
        rec["classification"] = stats.classify_run(ground_truth_label, notified, status)
        evidence = {"record": rec, "indicator_item": live_item, "classification_item": item, "audit": audit, "consolidated": consolidated,
                    "consolidation_saved_timestamps": consolidation_saved_timestamps,
                    "workload_details": details, "notifications_before": {"|".join(k): v for k, v in before_all.items()},
                    "notifications_after": {"|".join(k): v for k, v in after_all.items()},
                    "raw_prometheus_series": raw_series}
        stem = f"{scenario['name']}-{run_idx:02d}"
        evidence_dir = results_dir / "evidence"
        timeseries_dir = results_dir / "timeseries"
        evidence_dir.mkdir(parents=True, exist_ok=True)
        timeseries_dir.mkdir(parents=True, exist_ok=True)
        with (timeseries_dir / f"{stem}.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=TIMESERIES_FIELDS)
            writer.writeheader()
            writer.writerows(aligned)
        (evidence_dir / f"{stem}.json").write_text(json.dumps(evidence, indent=2) + "\n")
        return rec
    finally:
        if deployed:
            deploy.delete_scenario(scenario["manifest"])
        deploy.wait_namespace_empty(ns)


def version(command):
    try:
        proc = subprocess.run(command, capture_output=True, text=True, timeout=30)
        value = (proc.stdout or proc.stderr).strip().splitlines()
        return value[0] if value else f"exit {proc.returncode}"
    except Exception as exc:
        return f"unavailable: {exc}"


def load_runs(results_dir=None):
    path = (RESULTS if results_dir is None else results_dir) / "per_run.csv"
    if not path.exists():
        return []
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def write_outputs(cfg, runs, started_at, finished_at, results_dir):
    results_dir.mkdir(parents=True, exist_ok=True)
    tmp = results_dir / "per_run.csv.tmp"
    with tmp.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=PER_RUN_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(runs)
    tmp.replace(results_dir / "per_run.csv")
    summary = [stats.aggregate_scenario(sc["name"], planned_label(sc), [r for r in runs if r["scenario"] == sc["name"]]) for sc in cfg["scenarios"]]
    with (results_dir / "summary.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerows(summary)
    metadata = {"commit": version(["git", "-C", str(ROOT.parent.parent / "go-analyze"), "rev-parse", "HEAD"]),
                "dirty": bool(version(["git", "-C", str(ROOT.parent.parent / "go-analyze"), "status", "--porcelain"])),
                "configuration": cfg, "started_at": started_at, "finished_at": finished_at,
                "versions": {"python": platform.python_version(), "go": version(["go", "version"]),
                             "kubectl": version([*os.environ.get("KUBECTL", "kubectl").split(), "version", "--client"]),
                             "cluster": version([*os.environ.get("KUBECTL", "kubectl").split(), "version"])}}
    (results_dir / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--config")
    parser.add_argument("--reps", type=int)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--no-resume", action="store_true")
    parser.add_argument("--results-dir", type=Path, default=RESULTS)
    parser.add_argument("--scenarios")
    args = parser.parse_args(argv)
    cfg = config.load_config(args.config)
    scenarios = cfg["scenarios"]
    if args.scenarios is not None:
        selected = {name.strip() for name in args.scenarios.split(",") if name.strip()}
        unknown = selected - {scenario["name"] for scenario in scenarios}
        if unknown:
            parser.error(f"unknown scenarios: {', '.join(sorted(unknown))}")
        scenarios = [scenario for scenario in scenarios if scenario["name"] in selected]
    if args.reps is not None:
        scenarios = [dict(scenario, repetitions=args.reps) for scenario in scenarios]
    validate(dict(cfg, scenarios=scenarios))
    exp = cfg["experiment"]
    schedule = randomized_schedule(scenarios, exp["repetitions"], exp["seed"])
    if args.dry_run:
        log(f"DRY RUN seed={exp['seed']} rounds={len(schedule)}")
        for scenario, run_idx in schedule:
            maturation = scenario.get("maturation_seconds", exp["maturation_seconds"])
            log(f"{run_idx}: {scenario['name']} ({planned_label(scenario)}), maturation={maturation}s")
        return 0
    existing_runs = load_runs(args.results_dir)
    if any("measurement_start_utc" not in record for record in existing_runs):
        parser.error("the results directory contains legacy runs; choose a separate --results-dir")
    token = os.environ.get(exp["reset_token_env"], "")
    if not token:
        raise RuntimeError(f"missing reset token env {exp['reset_token_env']}")
    deploy.ensure_namespace(exp["namespace"])
    runs = [] if args.no_resume else existing_runs
    completed = {(r["scenario"], int(r["run"])) for r in runs if r.get("status") in ("valid", "invalid")}
    started = datetime.now(timezone.utc).isoformat()
    for scenario, idx in schedule:
        if (scenario["name"], idx) in completed:
            log(f"SKIP completed {scenario['name']} run={idx}")
            continue
        log(f"START {scenario['name']} run={idx}")
        try:
            rec = run_one(exp, scenario, idx, token, args.results_dir)
        except (KeyboardInterrupt, SystemExit):
            write_outputs(cfg, runs, started, datetime.now(timezone.utc).isoformat(), args.results_dir)
            raise
        except Exception as exc:
            rec = {key: None for key in PER_RUN_FIELDS}
            rec.update(scenario=scenario["name"], label=planned_label(scenario), planned_label=planned_label(scenario),
                       group=scenario.get("group", "baseline"), expected_behavior=scenario.get("expected_behavior"),
                       indicator=scenario["indicator"],
                       run=idx, status="error", classification="error", notified=False,
                       started_at=datetime.now(timezone.utc).isoformat(), timestamp=datetime.now(timezone.utc).isoformat(), error=str(exc))
        runs = [r for r in runs if not (r["scenario"] == scenario["name"] and int(r["run"]) == idx)] + [rec]
        write_outputs(cfg, runs, started, datetime.now(timezone.utc).isoformat(), args.results_dir)
        log(f"END {scenario['name']} run={idx} status={rec['status']} class={rec['classification']}")
    write_outputs(cfg, runs, started, datetime.now(timezone.utc).isoformat(), args.results_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
