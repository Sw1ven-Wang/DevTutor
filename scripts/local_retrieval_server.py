"""Serve pinned local models to the unchanged HTTP retrieval adapter on loopback."""

import argparse

from fastapi import FastAPI

from careerforge.adapters.local_retrieval import embed, rerank

app = FastAPI()


@app.post("/embeddings")
def embeddings(request: dict):
    return {
        "data": [
            {"index": i, "embedding": result} for i, result in enumerate(embed(request["input"]))
        ]
    }


@app.post("/rerank")
def reranking(request: dict):
    return {
        "results": [
            {"index": i, "relevance_score": result}
            for i, result in enumerate(rerank(request["query"], request["documents"]))
        ]
    }


if __name__ == "__main__":
    import uvicorn

    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--port", type=int, default=18847)
    uvicorn.run(app, host="127.0.0.1", port=args.parse_args().port, access_log=False)
