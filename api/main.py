import os
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, Field, StringConstraints

from src.monitor import timed_search
from src.search import ProductSearch

engine = {}


@asynccontextmanager
async def lifespan(app):
    engine["search"] = ProductSearch(os.getenv("DATA_DIR", "data"))
    yield


app = FastAPI(title="Product Search", lifespan=lifespan)


class SearchRequest(BaseModel):
    query: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
    k: int = Field(10, ge=1, le=20)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/search")
def search(req: SearchRequest):
    return {"results": timed_search(engine["search"], req.query, req.k,
                                    os.getenv("LOG_PATH", "logs.jsonl"))}
