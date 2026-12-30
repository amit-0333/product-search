# Workflow and Architecture

## 1. Build workflow (offline)
```mermaid
flowchart TD
  A[Amazon ESCI dataset] --> B[Clean and split by query]
  B --> C[Baselines: BM25 and untuned bge-small]
  B --> D[LoRA fine-tuning in Colab]
  C --> E[Evaluation: Recall, NDCG, MRR, latency]
  D --> E
  D --> F[Saved adapter]
  F --> G[Embed 254,066 products]
  G --> H[FAISS index]
  F --> I[Hugging Face files]
  H --> I
```

## 2. Search architecture (online)
```mermaid
flowchart TD
  U[User] -->|POST /search| API[FastAPI and input validation]
  API --> E[bge-small + LoRA: embed query]
  E --> F[FAISS exact search: top 100]
  F --> R[MiniLM cross-encoder: rerank]
  R --> T[Top 10 products]
  T --> U
  API --> L[Log: query, time, top score]
  L --> M[Monitoring report]
```

## 3. Delivery
```mermaid
flowchart LR
  G[GitHub push] --> CI[GitHub Actions: pytest]
  G --> D[Docker build in Codespaces]
  HF[Hugging Face files] --> D
  D --> C[Container serving the API]
```

## Parts
| Part | File | Job |
|---|---|---|
| Search | `src/search.py` | Embed, retrieve, rerank |
| Index | `src/build_index.py` | Build the FAISS index |
| Monitoring | `src/monitor.py` | Log searches and report weak ones |
| API | `api/main.py` | `/search` and `/health` |
| Tests | `tests/` | Check API validation and ranking order |
| Container | `Dockerfile` | Package the API with its model and index |

The public Gradio demo is planned and not yet deployed. The report command is run manually.
