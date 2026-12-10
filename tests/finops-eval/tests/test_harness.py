import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from harness import collect, run, stats


class HarnessTests(unittest.TestCase):
    def test_classification_excludes_invalid(self):
        self.assertEqual(stats.classify_run("positive", True), "TP")
        self.assertEqual(stats.classify_run("negative", True), "FP")
        rows = [{"status": "valid", "notified": True}, {"status": "invalid", "notified": True}]
        agg = stats.aggregate_scenario("cpu", "positive", rows)
        self.assertEqual((agg["TP"], agg["valid_runs"], agg["invalid_runs"]), (1, 1, 1))

    def test_wilson_interval(self):
        low, high = stats.wilson95(5, 10)
        self.assertLess(low, 0.5)
        self.assertGreater(high, 0.5)
        self.assertEqual(stats.wilson95(0, 0), (None, None))

    def test_exact_metric_labels(self):
        text = '\n'.join([
            'go_analyze_notifications_total{indicator="cpu_waste_ratio",scope="global",namespace="",pod="",container=""} 9',
            'go_analyze_notifications_total{indicator="cpu_waste_ratio",scope="workload",namespace="n",pod="p",container="c"} 2',
            'go_analyze_notifications_total{indicator="cpu_waste_ratio",scope="workload",namespace="n",pod="other",container="c"} 7',
        ])
        labels = {"indicator": "cpu_waste_ratio", "scope": "workload", "namespace": "n", "pod": "p", "container": "c"}
        self.assertEqual(collect.parse_metric(text, "go_analyze_notifications_total", labels), 2)

    def test_consolidation_saved_timestamps_preserve_fractional_seconds(self):
        timestamp = "2026-12-09T16:49:07.760835459Z"
        log = f'{timestamp} time=2026-12-09T16:49:07.760Z level=INFO msg="consolidation saved" id=42 workloads=4'
        self.assertEqual(collect.parse_consolidation_saved_timestamps(log), {"42": timestamp})

    def test_reproducible_randomization(self):
        scenarios = [{"name": "a"}, {"name": "b"}, {"name": "c"}, {"name": "d"}]
        first = [(x[0]["name"], x[1]) for x in run.randomized_schedule(scenarios, 3, 42)]
        second = [(x[0]["name"], x[1]) for x in run.randomized_schedule(scenarios, 3, 42)]
        self.assertEqual(first, second)
        self.assertNotEqual(first, [(s["name"], r) for r in range(1, 4) for s in scenarios])

    def test_maturation_validation(self):
        cfg = {"experiment": {"window_seconds": 10, "sustained_duration_seconds": 20, "margin_seconds": 5, "maturation_seconds": 35}, "scenarios": [{}]}
        with self.assertRaises(ValueError):
            run.validate(cfg)

    def test_csv_schema(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "per_run.csv"
            with path.open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=run.PER_RUN_FIELDS)
                writer.writeheader()
            self.assertIn("cpu_cost_usd", path.read_text())
            self.assertIn("detection_latency_seconds", path.read_text())

    def test_indicator_content_contract(self):
        original = collect.config.http_get_json
        collect.config.http_get_json = lambda _: {"content": [{"namespace": "n", "pod": "p", "container": "c"}]}
        try:
            self.assertEqual(collect.read_indicator("http://x", "n", "p", "c")["pod"], "p")
        finally:
            collect.config.http_get_json = original

    def test_resume_reads_incremental_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            results_dir = Path(directory)
            with (results_dir / "per_run.csv").open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=run.PER_RUN_FIELDS)
                writer.writeheader()
                writer.writerow({"scenario": "cpu_positive", "run": 1, "status": "valid"})
            self.assertEqual(run.load_runs(results_dir)[0]["scenario"], "cpu_positive")

    def test_validate_accepts_campaign_timing(self):
        cfg = {"experiment": {"window_seconds": 300, "sustained_duration_seconds": 300, "margin_seconds": 90, "maturation_seconds": 720}, "scenarios": [{}]}
        run.validate(cfg)


    def test_prometheus_range_query_parameters(self):
        payload = [{"metric": {}, "values": [[10, "2"]]}]
        with patch.object(collect.config, "http_get_json",
                          return_value={"status": "success", "data": {"result": payload}}) as get:
            result = collect.prometheus_query_range("http://prometheus", "rate(cpu[5m])", 10, 30)
        url = urlsplit(get.call_args.args[0])
        self.assertEqual(url.path, "/api/v1/query_range")
        self.assertEqual(parse_qs(url.query), {"query": ["rate(cpu[5m])"], "start": ["10"],
                                             "end": ["30"], "step": ["10s"]})
        self.assertEqual(result, payload)

    def test_expanded_schedule(self):
        cfg = run.config.load_config(str(run.ROOT / "experiment_expanded.yaml"))
        run.validate(cfg)
        exp = cfg["experiment"]
        schedule = run.randomized_schedule(cfg["scenarios"], exp["repetitions"], exp["seed"])
        self.assertEqual(len(schedule), 75)
        for group, expected in (("baseline", 20), ("boundary", 25), ("dynamic", 30)):
            self.assertEqual(sum(scenario["group"] == group for scenario, _ in schedule), expected)

    def test_round4_go_matches_scaled_binary_rounding(self):
        for value, expected in ((0.00005, 0.0001), (-0.00005, -0.0001),
                                (0.50005, 0.5001), (-0.50005, -0.5001),
                                (0.00015, 0.0001), (-0.00015, -0.0001)):
            with self.subTest(value=value):
                self.assertEqual(stats.round4_go(value), expected)
        self.assertEqual(stats.compute_waste_ratio(1, 3), 0.0)
        self.assertEqual(stats.compute_waste_ratio(1, -1), 1.0)

    def test_strict_threshold_and_duration(self):
        for value, expected in ((0.5000, []), (0.5001, [300])):
            result = stats.evaluate_sustained_series([(t, value) for t in range(0, 301, 60)], 0.50)
            self.assertEqual(result["notifications"], expected)

    def test_replay_preserves_the_microsecond_at_the_duration_boundary(self):
        unit = 1_000_000
        start = 1_797_000_000 * unit + 760835
        samples = [(start + elapsed * unit, 0.6) for elapsed in range(0, 300, 30)]
        for offset, expected in ((-1, "negative"), (0, "positive")):
            end = start + 300 * unit + offset
            result = stats.evaluate_sustained_series(
                [*samples, (end, 0.6)], 0.50, timestamp_units_per_second=unit,
            )
            self.assertEqual(result["label"], expected)
            self.assertEqual(result["max_sustained_seconds"], 300 + offset / unit)

    def test_gap_reset_and_cooldown(self):
        times = [0, 60, 120, 180, 241, 301, 361, 421, 481, 541]
        times.extend(range(601, 2402, 60))
        result = stats.evaluate_sustained_series([(t, 0.9) for t in times], 0.50)
        self.assertEqual(result["notifications"], [541, 2341])

    def test_ground_truth_from_aligned_prometheus_data(self):
        timestamps = list(range(0, 601, 10))
        patterns = {
            "sustained idle": ([0.2] * len(timestamps), "positive", 600),
            "transient idle": ([0.2 if 120 <= t < 330 else 0.85 for t in timestamps], "negative", 200),
            "oscillation": ([0.45 if t % 120 < 60 else 0.55 for t in timestamps], "negative", 50),
        }
        for name, (usage, expected, longest) in patterns.items():
            with self.subTest(pattern=name):
                raw = {"cpu_request": [{"values": [[t, "1"] for t in timestamps]}],
                       "cpu_used": [{"values": list(zip(timestamps, usage))}]}
                rows = list(run.align_raw_series(raw))
                result = stats.evaluate_sustained_series(
                    [(t, row["cpu_w_raw"]) for t, row in zip(timestamps, rows)], 0.50
                )
                self.assertEqual(result["label"], expected)
                self.assertEqual(result["max_sustained_seconds"], longest)

    def test_wrong_diagnoses_are_operationally_valid(self):
        cfg = run.config.load_config()
        exp = dict(cfg["experiment"], maturation_seconds=10, polling_seconds=10)
        scenario = next(s for s in cfg["scenarios"] if s["name"] == "cpu_positive")
        item = {"namespace": exp["namespace"], "pod": scenario["pod"], "container": scenario["container"],
                "cpu_waste_ratio": 0.3, "cpu_projected_monthly_waste_usd": 0,
                "memory_projected_monthly_waste_usd": 2, "projected_monthly_waste_usd": 1}
        audit = {"conclusive": True, "audited_scrapes_count": 1, "within_10pct_tolerance": False}
        cross = ("mem_waste_ratio", "workload", exp["namespace"], scenario["pod"], scenario["container"])
        for usage, notified, expected in ((0.7, True, "FP"), (0.2, False, "FN")):
            with self.subTest(classification=expected), tempfile.TemporaryDirectory() as directory:
                timestamps = range(0, 301, 10)
                raw = {"cpu_request": [{"values": [[t, "1"] for t in timestamps]}],
                       "cpu_used": [{"values": [[t, usage] for t in timestamps]}]}
                counter = int(notified)
                durations = [319, 990] if notified else [0]
                with (
                    patch.object(run, "reset"),
                    patch.object(run, "deploy"),
                    patch.object(run, "wait_for_series"),
                    patch.object(run, "time") as clock,
                    patch.object(run, "notification_snapshot", side_effect=[{}, {cross: 1}]),
                    patch.object(run, "collect_raw_series", return_value=raw),
                    patch.object(collect, "read_notification_counter", side_effect=[0, counter, counter]),
                    patch.object(collect, "read_sustained_duration", side_effect=durations),
                    patch.object(collect, "read_indicator", return_value=item),
                    patch.object(collect, "audit_cost", return_value=audit),
                    patch.object(collect, "read_consolidated", return_value={"totalItems": 1}),
                    patch.object(collect, "read_consolidation_saved_timestamps", return_value={}),
                    patch.object(collect, "read_workload_details", return_value={"current": {}}),
                ):
                    clock.monotonic.side_effect = [0, 1, 2, 10]
                    row = run.run_one(exp, scenario, 1, "token", Path(directory))
                self.assertEqual((row["status"], row["classification"]), ("valid", expected))
                self.assertEqual(row["detection_latency_seconds"], 19 if notified else None)
                self.assertTrue(row["cross_notification"])
                for field in ("within_tolerance", "sum_ok", "cost_positive_check", "ratio_matches_plan"):
                    self.assertIs(row[field], False)
                evidence = Path(directory) / "evidence" / "cpu_positive-01.json"
                self.assertEqual(json.loads(evidence.read_text())["raw_prometheus_series"], raw)
                timeseries = Path(directory) / "timeseries" / "cpu_positive-01.csv"
                with timeseries.open(newline="") as handle:
                    self.assertEqual(len(list(csv.DictReader(handle))), 31)
                self.assertEqual(stats.confusion_matrix([row])[expected], 1)


if __name__ == "__main__":
    unittest.main()
