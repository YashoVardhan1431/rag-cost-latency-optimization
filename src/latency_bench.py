"""
Benchmark harness for comparing latency across configuration choices
(e.g. chunk size, top-k, model choice) using a pluggable pipeline function.

This module contains the benchmarking logic and statistics only — it does
not assume Bedrock is available, so it's fully testable with a mock function.
"""
import time
import statistics
from typing import Callable, List, Dict, Any


def benchmark_fn(fn: Callable[[], Any], n_runs: int = 5) -> Dict[str, float]:
    """Run `fn` n_runs times and return latency statistics in seconds."""
    latencies = []
    for _ in range(n_runs):
        start = time.perf_counter()
        fn()
        latencies.append(time.perf_counter() - start)

    return {
        "n_runs": n_runs,
        "mean_s": statistics.mean(latencies),
        "median_s": statistics.median(latencies),
        "min_s": min(latencies),
        "max_s": max(latencies),
        "stdev_s": statistics.stdev(latencies) if n_runs > 1 else 0.0,
    }


def compare_configs(
    configs: Dict[str, Callable[[], Any]], n_runs: int = 5
) -> Dict[str, Dict[str, float]]:
    """Benchmark multiple named configurations and return results for each,
    so they can be compared side by side.

    Example:
        compare_configs({
            "chunk_size_400": lambda: pipeline(chunk_size=400),
            "chunk_size_800": lambda: pipeline(chunk_size=800),
        })
    """
    return {name: benchmark_fn(fn, n_runs) for name, fn in configs.items()}


def format_comparison_table(results: Dict[str, Dict[str, float]]) -> str:
    """Render benchmark results as a simple markdown table for a README/report."""
    header = "| Config | Mean (s) | Median (s) | Min (s) | Max (s) | Stdev (s) |"
    separator = "|---|---|---|---|---|---|"
    rows = [header, separator]
    for name, stats in results.items():
        rows.append(
            f"| {name} | {stats['mean_s']:.4f} | {stats['median_s']:.4f} | "
            f"{stats['min_s']:.4f} | {stats['max_s']:.4f} | {stats['stdev_s']:.4f} |"
        )
    return "\n".join(rows)
