from dataclasses import replace

import pytest

from careerforge.adapters import local_retrieval
from careerforge.adapters.model import OpenAICompatibleProvider
from careerforge.config import Settings
from careerforge.models import KnowledgeDocument


@pytest.mark.asyncio
async def test_local_roles_use_existing_provider_without_http(monkeypatch):
    pytest.importorskip("fastembed")
    monkeypatch.setenv("CAREERFORGE_LOCAL_RETRIEVAL_MODELS", "1")
    settings = Settings.from_env()
    monkeypatch.setattr(
        local_retrieval, "embed", lambda texts: [[float(len(text))] * 768 for text in texts]
    )
    monkeypatch.setattr(
        local_retrieval, "rerank", lambda query, docs: [float(len(doc)) for doc in docs]
    )
    provider = OpenAICompatibleProvider(settings)
    embedded = await provider.complete({"role": "embedding", "context": {"texts": ["x", "yy"]}})
    assert settings.embedding_model == "jinaai/jina-embeddings-v2-base-code"
    assert len(embedded.structured["vectors"][0]) == settings.embedding_dimensions == 768
    assert [vector[0] for vector in embedded.structured["vectors"]] == [1.0, 2.0]
    ranked = await provider.complete(
        {"role": "reranker", "context": {"query": "x", "documents": ["a", "bb"]}}
    )
    assert ranked.structured["scores"] == [{"index": 0, "score": 1.0}, {"index": 1, "score": 2.0}]


def test_pinned_code_model_uses_cpu_onnx(monkeypatch):
    fastembed = pytest.importorskip("fastembed")
    installed = next(
        model
        for model in fastembed.TextEmbedding.list_supported_models()
        if model["model"] == local_retrieval.EMBEDDING_MODEL
    )
    assert (installed["model_file"], installed["dim"]) == ("onnx/model.onnx", 768)
    local_retrieval.embedding.cache_clear()

    def snapshot(repo, revision, path):
        assert (repo, revision, path) == (
            "jinaai/jina-embeddings-v2-base-code",
            "516f4baf13dec4ddddda8631e019b5737c8bc250",
            "onnx/model.onnx",
        )
        return "/cached/pin"

    monkeypatch.setattr(local_retrieval, "snapshot", snapshot)
    monkeypatch.setattr(fastembed, "TextEmbedding", lambda model, **kwargs: kwargs)
    try:
        assert local_retrieval.embedding() == {
            "specific_model_path": "/cached/pin",
            "providers": ["CPUExecutionProvider"],
            "threads": 1,
        }
    finally:
        local_retrieval.embedding.cache_clear()


def test_local_documents_embed_verbatim_approved_source(env, monkeypatch):
    service = env["app"].retrieval
    monkeypatch.setattr(
        service.db, "settings", replace(service.db.settings, local_retrieval_models=True)
    )
    document = KnowledgeDocument(search_text="deduplicated lexical tokens")
    citation = {"path": "src/main.py", "quote": "def f():\n    return '雪'\n"}
    pack = {"title": "Unrelated title", "citations": [citation, citation]}
    assert (
        service._document_embedding_text(pack, document)
        == "src/main.py\ndef f():\n    return '雪'\n"
    )
