"""자동 테스트: pytest
임베딩 모델 없이(BM25만) 돌아가도록 만들어 GitHub Actions에서도 실행됩니다."""
from pathlib import Path

import yaml

from eval.run_eval import evaluate
from rag.answer import build_prompt, generate
from rag.ingest import load_chunks
from rag.retriever import Retriever, tokenize

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def test_chunks_have_source_and_lines():
    chunks = load_chunks(DATA)
    assert len(chunks) > 20
    for c in chunks:
        assert c.source and c.section
        assert 1 <= c.start_line <= c.end_line
        assert len(c.text) >= 20


def test_tokenize_keeps_network_terms():
    toks = tokenize("leaf2 RT를 65000:999로 변경, next-hop 10.0.0.12")
    assert "65000:999" in toks and "10.0.0.12" in toks and "next-hop" in toks
    assert "변경" in toks


def test_retrieval_quality_bm25():
    """평가셋 기준 정답 근거가 상위 3개 안에 80% 이상 들어와야 함 (회귀 방지)"""
    items = yaml.safe_load((ROOT / "eval/questions.yaml").read_text(encoding="utf-8"))
    r = Retriever(data_dir=DATA, use_embeddings=False)
    res = evaluate(r, items, mode="bm25", k=3)
    assert res["hit@3"] >= 0.8, res["rows"]


def test_prompt_contains_numbered_sources():
    r = Retriever(data_dir=DATA, use_embeddings=False)
    hits = r.search("route-target 오설정", k=2)
    prompt = build_prompt("route-target 오설정", hits)
    assert "[1] 출처:" in prompt and "[2] 출처:" in prompt
    assert "근거에 없으면" in prompt


def test_answer_without_llm(monkeypatch):
    """로컬 모델도 API 키도 없으면 근거 목록만 돌려줘야 함"""
    monkeypatch.setenv("LLM_BACKEND", "none")
    r = Retriever(data_dir=DATA, use_embeddings=False)
    hits = r.search("spine1 장애", k=3)
    text, backend = generate("spine1 장애", hits)
    assert backend == "none" and "[1]" in text


def test_ollama_unreachable_is_detected(monkeypatch):
    monkeypatch.setenv("OLLAMA_URL", "http://127.0.0.1:9")
    from rag.answer import ollama_available
    assert ollama_available(timeout=0.5) is False
