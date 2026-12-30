from fastapi.testclient import TestClient

import api.main as main


class FakeEngine:
    def search(self, query, k):
        return [{"title": query}] * k


main.engine["search"] = FakeEngine()
client = TestClient(main.app)


def test_search_returns_k_results():
    r = client.post("/search", json={"query": "mouse", "k": 3})
    assert r.status_code == 200
    assert len(r.json()["results"]) == 3


def test_empty_query_rejected():
    assert client.post("/search", json={"query": "   "}).status_code == 422


def test_large_k_rejected():
    assert client.post("/search", json={"query": "mouse", "k": 500}).status_code == 422
