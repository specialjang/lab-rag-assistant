"""하이브리드 검색: BM25(키워드) + 임베딩(의미)을 RRF로 합칩니다.

- BM25: 명령어, IP, 에러 문구처럼 글자가 정확히 맞아야 하는 질문에 강함
- 임베딩: "통신이 왜 끊겨?"처럼 표현이 달라도 뜻이 같은 질문에 강함
- 임베딩 라이브러리(fastembed)가 없거나 모델을 못 받으면 BM25만으로 동작
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from rank_bm25 import BM25Okapi

from .ingest import Chunk, load_chunks

import os

# fastembed가 지원하는 다국어(한국어 포함) 모델. 환경변수 EMBED_MODEL로 바꿀 수 있음
EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
# e5 계열 모델만 "query: / passage: " 접두어가 필요함
_E5 = "e5" in EMBED_MODEL.lower()
RRF_K = 60
_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/\-]*|[가-힣]+")


def tokenize(text: str) -> list[str]:
    """영문·숫자·IP·RT 값은 통째로, 한글은 단어와 2글자 묶음(bigram)으로 나눕니다.
    형태소 분석기 없이도 '장애가'와 '장애'가 서로 맞도록 하기 위함입니다."""
    tokens: list[str] = []
    for tok in _TOKEN.findall(text.lower()):
        tok = tok.strip("._:/-")
        if not tok:
            continue
        if re.match(r"[가-힣]", tok):
            tokens.append(tok)
            tokens += [tok[i : i + 2] for i in range(len(tok) - 1)]
        else:
            tokens.append(tok)
            if "." in tok and not re.match(r"^\d+(\.\d+){3}", tok):
                tokens += [p for p in tok.split(".") if p]
    return tokens


class Retriever:
    def __init__(self, data_dir: str | Path = "data", use_embeddings: bool = True,
                 cache_dir: str | Path = ".index"):
        self.chunks: list[Chunk] = load_chunks(data_dir)
        self.bm25 = BM25Okapi([tokenize(f"{c.section}\n{c.text}") for c in self.chunks])
        self.embedder = None
        self.doc_vecs = None
        if use_embeddings:
            self._init_embeddings(Path(cache_dir))

    # ---------- 임베딩 (선택) ----------
    def _init_embeddings(self, cache_dir: Path) -> None:
        try:
            import numpy as np
            from fastembed import TextEmbedding
        except ImportError:
            return
        try:
            self.embedder = TextEmbedding(EMBED_MODEL)
        except Exception as e:  # 모델 다운로드 실패 등
            print(f"[retriever] 임베딩 모델을 불러오지 못해 BM25만 사용합니다: {e}")
            return
        texts = [("passage: " if _E5 else "") + f"{c.section}\n{c.text}" for c in self.chunks]
        key = hashlib.sha256((EMBED_MODEL + "\0".join(texts)).encode()).hexdigest()[:16]
        cache = cache_dir / f"emb-{key}.npy"
        if cache.exists():
            self.doc_vecs = np.load(cache)
        else:
            vecs = np.array(list(self.embedder.embed(texts)), dtype="float32")
            vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)
            cache_dir.mkdir(parents=True, exist_ok=True)
            np.save(cache, vecs)
            self.doc_vecs = vecs

    @property
    def mode(self) -> str:
        return "hybrid" if self.doc_vecs is not None else "bm25"

    # ---------- 검색 ----------
    def _bm25_rank(self, query: str) -> list[int]:
        scores = self.bm25.get_scores(tokenize(query))
        return [i for i in sorted(range(len(scores)), key=lambda i: -scores[i]) if scores[i] > 0]

    def _dense_rank(self, query: str) -> list[int]:
        import numpy as np
        q = np.array(next(iter(self.embedder.embed([("query: " if _E5 else "") + query]))), dtype="float32")
        q /= np.linalg.norm(q)
        sims = self.doc_vecs @ q
        return list(np.argsort(-sims))

    def search(self, query: str, k: int = 4, mode: str | None = None) -> list[tuple[Chunk, float]]:
        mode = mode or self.mode
        ranks = [self._bm25_rank(query)]
        if mode == "hybrid" and self.doc_vecs is not None:
            ranks.append(self._dense_rank(query))
        fused: dict[int, float] = {}
        for rank in ranks:
            for pos, idx in enumerate(rank[:50]):
                fused[idx] = fused.get(idx, 0.0) + 1.0 / (RRF_K + pos + 1)
        best = sorted(fused.items(), key=lambda x: -x[1])[:k]
        return [(self.chunks[i], score) for i, score in best]


def dump_chunks(data_dir: str = "data") -> str:
    return json.dumps([c.to_dict() for c in load_chunks(data_dir)], ensure_ascii=False, indent=1)
