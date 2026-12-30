# End-to-End Product Search with a LoRA-Tuned Embedding Model

Type a shopping query and get the 10 most relevant products from a catalogue of 254,066 US products.

```mermaid
flowchart LR
  Q[Query] --> E[bge-small + LoRA] --> F[FAISS top 100] --> R[MiniLM reranker] --> T[Top 10]
```

## Data
[Amazon Shopping Queries Dataset](https://github.com/amazon-science/esci-data), US English, small version.

| Split | Queries |
|---|---|
| Train (final model) | 20,388 |
| Validation | 500 |
| Official test | 8,956 |

No query appears in two splits. Exact matches are positives and Irrelevant results are hard negatives (a random product if a query has none). Substitutes and Complements are not used in training. NDCG gains: E=1, S=0.1, C=0.01, I=0.

## Test results
| Method | Recall@10 | NDCG@10 | MRR@100 | Latency (ms) |
|---|---|---|---|---|
| BM25 (CPU) | 0.3094 | 0.3422 | 0.5049 | 304.5 |
| bge-small, untuned | 0.3472 | 0.3814 | 0.5528 | 14.7 |
| bge-small, LoRA tuned | 0.3435 | 0.3825 | 0.5530 | 20.9 |
| Tuned + reranker | 0.3785 | 0.4198 | 0.5950 | 87.2 |

Model latencies were measured on a Colab T4 GPU.

**LoRA tuning gave no meaningful gain on the test set.** The reranker gave the improvement. It was not tested on top of the untuned model.

## Experiments (validation)
| Run | Recall@10 | NDCG@10 |
|---|---|---|
| Untuned | 0.3436 | 0.3779 |
| 5,000 queries, lr 1e-4 | 0.3423 | 0.3786 |
| 5,000 queries, lr 2e-5 | 0.3285 | 0.3650 |
| 20,388 queries, lr 1e-4, 1 epoch | 0.3504 | 0.3866 |

## Limitations
- Misses negation ("without") and sizes ("15 ft").
- Weak on some typos, Spanish queries and vague queries.
- Uses only title, brand and colour.
- Unjudged products count as wrong, so scores may understate quality.

## Monitoring
On 500 validation queries, the 10% with the lowest reranker scores failed (no exact product in the top 10) 66% of the time, against 17% for the rest.

## Run it
```bash
docker build -t product-search .
docker run -p 8000:8000 product-search
curl -X POST http://localhost:8000/search -H "Content-Type: application/json" -d '{"query":"wireless mouse","k":10}'
```
Model and index: [Hugging Face](https://huggingface.co/amit-033/product-search-files). Training and evaluation: `notebooks/product_search.ipynb`.
