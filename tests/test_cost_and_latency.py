import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from cost_model import (
    PricingConfig,
    estimate_embedding_cost,
    estimate_generation_cost,
    estimate_query_cost,
    project_monthly_cost,
)
from latency_bench import benchmark_fn, compare_configs, format_comparison_table


def test_estimate_embedding_cost_zero_tokens():
    assert estimate_embedding_cost(0) == 0.0


def test_estimate_embedding_cost_scales_linearly():
    pricing = PricingConfig()
    cost_1k = estimate_embedding_cost(1000, pricing)
    cost_2k = estimate_embedding_cost(2000, pricing)
    assert abs(cost_2k - 2 * cost_1k) < 1e-9


def test_estimate_generation_cost_output_pricier_than_input():
    pricing = PricingConfig()
    input_only = estimate_generation_cost(1000, 0, pricing)
    output_only = estimate_generation_cost(0, 1000, pricing)
    assert output_only > input_only


def test_estimate_query_cost_returns_expected_keys():
    result = estimate_query_cost(20, 1500, 200)
    assert "embedding_cost_usd" in result
    assert "generation_cost_usd" in result
    assert "total_cost_usd" in result
    assert result["total_cost_usd"] == round(
        result["embedding_cost_usd"] + result["generation_cost_usd"], 6
    )


def test_project_monthly_cost_scales_with_queries():
    low = project_monthly_cost(queries_per_day=10)
    high = project_monthly_cost(queries_per_day=1000)
    assert high["monthly_query_cost_usd"] > low["monthly_query_cost_usd"]
    # Fixed OpenSearch cost should be identical regardless of query volume
    assert low["monthly_opensearch_fixed_cost_usd"] == high["monthly_opensearch_fixed_cost_usd"]


def test_benchmark_fn_returns_expected_stats():
    result = benchmark_fn(lambda: time.sleep(0.001), n_runs=3)
    assert result["n_runs"] == 3
    assert result["min_s"] <= result["mean_s"] <= result["max_s"]


def test_compare_configs_runs_all_named_configs():
    results = compare_configs(
        {
            "fast": lambda: None,
            "slow": lambda: time.sleep(0.002),
        },
        n_runs=2,
    )
    assert "fast" in results and "slow" in results
    assert results["slow"]["mean_s"] > results["fast"]["mean_s"]


def test_format_comparison_table_contains_all_configs():
    results = {"config_a": {"mean_s": 0.1, "median_s": 0.1, "min_s": 0.09, "max_s": 0.11, "stdev_s": 0.01}}
    table = format_comparison_table(results)
    assert "config_a" in table
    assert "Mean (s)" in table
