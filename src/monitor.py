import json
import time

import pandas as pd


def timed_search(engine, query, k, log_path):
    start = time.perf_counter()
    results = engine.search(query, k)
    row = {"query": query,
           "ms": round((time.perf_counter() - start) * 1000, 1),
           "top_score": results[0].get("score") if results else None}
    with open(log_path, "a") as f:
        f.write(json.dumps(row) + "\n")
    return results


def report(log_path):
    log = pd.read_json(log_path, lines=True)
    cut = log.top_score.quantile(0.10)
    weak = log[log.top_score <= cut].sort_values("top_score")
    lines = ["# Monitoring report",
             f"Searches: {len(log)}",
             f"Latency ms: median {log.ms.median():.0f}, p95 {log.ms.quantile(0.95):.0f}",
             f"Weak results (lowest 10% of top scores, <= {cut:.2f}): {len(weak)}",
             "## Weakest queries"]
    lines += [f"- {r.query} ({r.top_score:.2f})" for r in weak.head(10).itertuples()]
    return "\n\n".join(lines[:5]) + "\n" + "\n".join(lines[5:])
