import faiss
import numpy as np
import pandas as pd
from sentence_transformers import CrossEncoder, SentenceTransformer

PREFIX = "Represent this sentence for searching relevant passages: "


class ProductSearch:
    def __init__(self, root):
        self.cat = pd.read_parquet(f"{root}/catalogue.parquet")
        self.index = faiss.read_index(f"{root}/index.faiss")
        self.model = SentenceTransformer(f"{root}/more_data")
        self.reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

    def search(self, query, k=10):
        query = " ".join(query.lower().split())
        v = self.model.encode([PREFIX + query], normalize_embeddings=True)
        _, found = self.index.search(v.astype("float32"), 100)
        cand = self.cat.iloc[found[0]]
        scores = self.reranker.predict([(query, t) for t in cand.text])
        order = np.argsort(-scores)[:k]
        return [{"product_id": cand.product_id.iloc[i], "title": cand.text.iloc[i],
                 "score": float(scores[i])} for i in order]
