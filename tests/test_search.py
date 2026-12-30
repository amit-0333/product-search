import faiss
import numpy as np
import pandas as pd

from src.search import ProductSearch


class FakeModel:
    def encode(self, texts, **kwargs):
        return np.ones((1, 4), dtype="float32")


class FakeReranker:
    def predict(self, pairs):
        return np.array([float(text) for _, text in pairs])


def test_reranker_sets_the_order():
    engine = ProductSearch.__new__(ProductSearch)
    engine.cat = pd.DataFrame({"product_id": range(100), "text": [str(i) for i in range(100)]})
    engine.index = faiss.IndexFlatIP(4)
    engine.index.add(np.ones((100, 4), dtype="float32"))
    engine.model, engine.reranker = FakeModel(), FakeReranker()
    ids = [r["product_id"] for r in engine.search("Mouse", k=3)]
    assert ids == [99, 98, 97]
