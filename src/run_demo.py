"""
Demo: compares mock retrieval latency across different simulated "chunk
counts" (proxy for chunk-size trade-offs), and prints a monthly cost
projection. Swap the mock functions for real pipeline calls to get
real numbers — see README.
"""
import time
from latency_bench import compare_configs, format_comparison_table
from cost_model import project_monthly_cost


def _mock_retrieval(num_chunks: int):
    """Simulates retrieval cost scaling with number of chunks searched —
    replace with a real call to your vector store for actual numbers."""
    time.sleep(0.0005 * num_chunks)


if __name__ == "__main__":
    print("=== Latency comparison: retrieval cost vs. chunk count ===\n")
    results = compare_configs(
        {
            "small_chunks_top_k_8": lambda: _mock_retrieval(8),
            "medium_chunks_top_k_4": lambda: _mock_retrieval(4),
            "large_chunks_top_k_2": lambda: _mock_retrieval(2),
        },
        n_runs=5,
    )
    print(format_comparison_table(results))

    print("\n\n=== Monthly cost projection ===\n")
    for qpd in [10, 100, 1000]:
        projection = project_monthly_cost(queries_per_day=qpd)
        print(f"At {qpd} queries/day: ${projection['monthly_total_usd']}/month "
              f"(query cost: ${projection['monthly_query_cost_usd']}, "
              f"OpenSearch fixed: ${projection['monthly_opensearch_fixed_cost_usd']})")

    print("\nNote: pricing constants in cost_model.py are placeholders — "
          "replace with current AWS pricing before treating these numbers as real.")
