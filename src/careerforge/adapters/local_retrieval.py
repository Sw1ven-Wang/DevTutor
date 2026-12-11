"""Pinned, CPU-only embedding and reranking shared by native and loopback adapters."""

from functools import lru_cache
from pathlib import Path
from typing import Any

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
EMBEDDING_DIMENSIONS = 384
EMBEDDING_REPO = "Qdrant/bge-small-en-v1.5-onnx-Q"
EMBEDDING_REVISION = "aa8f8b060edb00e03bfdd08813a2949946c8ba55"
RERANK_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"
RERANK_REVISION = "a09144355adeed5f58c8ed011d209bf8ee5a1fec"


def snapshot(repo: str, revision: str, model_file: str) -> str:
    from huggingface_hub import snapshot_download
    from huggingface_hub.errors import LocalEntryNotFoundError

    options: dict[str, Any] = {
        "revision": revision,
        "allow_patterns": ["*.json", model_file],
        "cache_dir": Path.home() / ".cache" / "careerforge" / "retrieval-models",
        "max_workers": 2,
        "token": False,
    }
    try:
        cached = snapshot_download(repo, local_files_only=True, **options)
        if (Path(cached) / model_file).is_file() and (Path(cached) / "tokenizer.json").is_file():
            return cached
    except LocalEntryNotFoundError:
        pass
    return snapshot_download(repo, **options)


@lru_cache(maxsize=1)
def embedding():
    from fastembed import TextEmbedding

    return TextEmbedding(
        EMBEDDING_MODEL,
        specific_model_path=snapshot(EMBEDDING_REPO, EMBEDDING_REVISION, "model_optimized.onnx"),
        providers=["CPUExecutionProvider"],
        threads=1,
    )


@lru_cache(maxsize=1)
def reranker():
    from fastembed.rerank.cross_encoder import TextCrossEncoder

    return TextCrossEncoder(
        RERANK_MODEL,
        specific_model_path=snapshot(RERANK_MODEL, RERANK_REVISION, "onnx/model.onnx"),
        providers=["CPUExecutionProvider"],
        threads=1,
    )


def embed(texts: list[str]) -> list[list[float]]:
    return [item.tolist() for item in embedding().embed(texts, batch_size=16)]


def rerank(query: str, documents: list[str]) -> list[float]:
    return [float(item) for item in reranker().rerank(query, documents, batch_size=8)]
