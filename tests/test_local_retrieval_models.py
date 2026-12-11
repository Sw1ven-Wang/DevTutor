import pytest

from careerforge.adapters import local_retrieval
from careerforge.adapters.model import OpenAICompatibleProvider
from careerforge.config import Settings


@pytest.mark.asyncio
async def test_local_roles_use_existing_provider_without_http(monkeypatch):
    pytest.importorskip("fastembed")
    monkeypatch.setenv("CAREERFORGE_LOCAL_RETRIEVAL_MODELS", "1")
    settings = Settings.from_env()
    monkeypatch.setattr(
        local_retrieval, "embed", lambda texts: [[float(len(text))] * 384 for text in texts]
    )
    monkeypatch.setattr(
        local_retrieval, "rerank", lambda query, docs: [float(len(doc)) for doc in docs]
    )
    provider = OpenAICompatibleProvider(settings)
    embedded = await provider.complete({"role": "embedding", "context": {"texts": ["x", "yy"]}})
    assert [vector[0] for vector in embedded.structured["vectors"]] == [1.0, 2.0]
    ranked = await provider.complete(
        {"role": "reranker", "context": {"query": "x", "documents": ["a", "bb"]}}
    )
    assert ranked.structured["scores"] == [{"index": 0, "score": 1.0}, {"index": 1, "score": 2.0}]
