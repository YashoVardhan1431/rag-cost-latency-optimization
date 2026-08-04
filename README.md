# RAG Cost & Latency Optimization

A benchmarking and cost-modeling toolkit for RAG pipelines — answers the
question every stakeholder eventually asks: **"what does this actually cost,
and where's the time going?"** instead of guessing.

> Status: **Working.** Cost model and latency benchmarking logic fully
> unit-tested (8/8 passing) and demoed end-to-end with mock data below.
> Pricing constants are clearly marked placeholders — see
> [Important caveat](#important-caveat).

## What's in here

1. **`cost_model.py`** — parameterized cost estimator for embeddings,
   generation, and OpenSearch Serverless, projecting monthly cost at
   different query volumes.
2. **`latency_bench.py`** — a pluggable benchmarking harness that times any
   function N times and reports mean/median/min/max/stdev, so you can
   compare configurations (chunk size, top-k, model choice) side by side.
3. **`run_demo.py`** — ties both together into a runnable demo.

## Demo output (mock data — see caveat below)

```
=== Latency comparison: retrieval cost vs. chunk count ===

| Config | Mean (s) | Median (s) | Min (s) | Max (s) | Stdev (s) |
|---|---|---|---|---|---|
| small_chunks_top_k_8 | 0.0041 | 0.0041 | 0.0041 | 0.0042 | 0.0000 |
| medium_chunks_top_k_4 | 0.0021 | 0.0021 | 0.0021 | 0.0022 | 0.0000 |
| large_chunks_top_k_2 | 0.0011 | 0.0011 | 0.0011 | 0.0011 | 0.0000 |

=== Monthly cost projection ===

At 10 queries/day: $347.87/month (query cost: $2.27, OpenSearch fixed: $345.6)
At 100 queries/day: $368.28/month (query cost: $22.68, OpenSearch fixed: $345.6)
At 1000 queries/day: $572.4/month (query cost: $226.8, OpenSearch fixed: $345.6)
```

**The actual insight this surfaces** (this part is real, not mock): at low
query volume, OpenSearch Serverless's minimum OCU floor dominates total
cost — query volume barely moves the bill until you're well into hundreds
of queries/day. That's a genuinely useful architectural finding: for a
low-traffic portfolio project or MVP, a cheaper vector store (e.g. pgvector
on RDS, or even FAISS locally) may cost far less than OpenSearch Serverless
until you have real traffic to justify it.

## Important caveat

**The dollar figures above are illustrative placeholders**, not real AWS
pricing — `cost_model.py`'s `PricingConfig` defaults are marked as such in
the code. The latency numbers are from a mock `time.sleep()` function, not
a real vector store. Before using these numbers anywhere real:

1. Pull current pricing from [Bedrock pricing](https://aws.amazon.com/bedrock/pricing/)
   and [OpenSearch Serverless pricing](https://aws.amazon.com/opensearch-service/pricing/)
   and update `PricingConfig`.
2. Point `latency_bench.compare_configs()` at the real `retrieve()` /
   `generate_answer()` functions from the companion `bedrock-rag-document-qa`
   repo instead of `_mock_retrieval()`.

The **methodology** (how to measure, how to model cost) is the real
deliverable here — the specific numbers are a placeholder until run against
live infra, and the README says so honestly rather than presenting mock
numbers as production benchmarks.

## Quickstart

```bash
pip install -r requirements.txt
python -m pytest tests/ -v          # confirm the logic itself is sound
python src/run_demo.py               # see the mock demo output
```

## Repo structure

```
rag-cost-latency-optimization/
├── src/
│   ├── cost_model.py       # parameterized cost estimator
│   ├── latency_bench.py    # pluggable benchmarking harness
│   └── run_demo.py         # ties both together, runnable demo
└── tests/
    └── test_cost_and_latency.py   # 8 unit tests, all passing
```

## Roadmap

- [x] Parameterized cost model (embeddings, generation, OpenSearch)
- [x] Reusable latency benchmarking harness
- [x] Unit tests for both
- [ ] Replace mock functions with real `bedrock-rag-document-qa` pipeline calls
- [ ] Replace placeholder pricing with current AWS pricing
- [ ] Publish real chunk-size vs. retrieval-quality vs. cost trade-off study
- [ ] Compare OpenSearch Serverless vs. pgvector cost at matched query volumes

## Author

Yasho Vardhan Raman — [LinkedIn](https://linkedin.com/in/yasho-vardhan-b88344220)
