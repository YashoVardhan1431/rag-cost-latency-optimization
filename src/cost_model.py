"""
Cost estimation model for a Bedrock-based RAG pipeline, parameterized so you
can plug in real pricing and usage numbers rather than trusting hardcoded
guesses. Pricing constants below are placeholders — see README for where to
get current figures before publishing any cost claim.
"""
from dataclasses import dataclass


@dataclass
class PricingConfig:
    # All prices are illustrative placeholders in USD.
    # Replace with current values from https://aws.amazon.com/bedrock/pricing/
    # and https://aws.amazon.com/opensearch-service/pricing/ before relying
    # on these numbers for any real decision or public claim.
    embedding_price_per_1k_tokens: float = 0.00002
    generation_input_price_per_1k_tokens: float = 0.003
    generation_output_price_per_1k_tokens: float = 0.015
    opensearch_ocu_hour_price: float = 0.24
    opensearch_min_ocus: float = 2.0  # indexing + search OCU floor


def estimate_embedding_cost(num_tokens: int, pricing: PricingConfig = PricingConfig()) -> float:
    return (num_tokens / 1000) * pricing.embedding_price_per_1k_tokens


def estimate_generation_cost(
    input_tokens: int, output_tokens: int, pricing: PricingConfig = PricingConfig()
) -> float:
    input_cost = (input_tokens / 1000) * pricing.generation_input_price_per_1k_tokens
    output_cost = (output_tokens / 1000) * pricing.generation_output_price_per_1k_tokens
    return input_cost + output_cost


def estimate_opensearch_cost(hours: float, pricing: PricingConfig = PricingConfig()) -> float:
    return hours * pricing.opensearch_min_ocus * pricing.opensearch_ocu_hour_price


def estimate_query_cost(
    retrieval_input_tokens: int,
    generation_input_tokens: int,
    generation_output_tokens: int,
    pricing: PricingConfig = PricingConfig(),
) -> dict:
    """Cost of a single query: one embedding call (the query text) plus one
    generation call. OpenSearch cost is excluded here since it's a fixed
    hourly cost, not per-query — see estimate_opensearch_cost separately."""
    embedding_cost = estimate_embedding_cost(retrieval_input_tokens, pricing)
    generation_cost = estimate_generation_cost(
        generation_input_tokens, generation_output_tokens, pricing
    )
    return {
        "embedding_cost_usd": round(embedding_cost, 6),
        "generation_cost_usd": round(generation_cost, 6),
        "total_cost_usd": round(embedding_cost + generation_cost, 6),
    }


def project_monthly_cost(
    queries_per_day: int,
    avg_query_tokens: int = 20,
    avg_context_tokens: int = 1500,
    avg_answer_tokens: int = 200,
    pricing: PricingConfig = PricingConfig(),
) -> dict:
    per_query = estimate_query_cost(
        retrieval_input_tokens=avg_query_tokens,
        generation_input_tokens=avg_context_tokens + avg_query_tokens,
        generation_output_tokens=avg_answer_tokens,
        pricing=pricing,
    )
    monthly_queries = queries_per_day * 30
    monthly_query_cost = per_query["total_cost_usd"] * monthly_queries
    monthly_opensearch_cost = estimate_opensearch_cost(hours=24 * 30, pricing=pricing)

    return {
        "monthly_queries": monthly_queries,
        "monthly_query_cost_usd": round(monthly_query_cost, 2),
        "monthly_opensearch_fixed_cost_usd": round(monthly_opensearch_cost, 2),
        "monthly_total_usd": round(monthly_query_cost + monthly_opensearch_cost, 2),
        "note": "OpenSearch Serverless minimum OCU floor dominates cost at low query volume — see README.",
    }
