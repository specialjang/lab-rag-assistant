"""터미널에서 질문하기: python -m rag.cli "BGP가 Active에서 안 올라와요" """
import argparse

from .answer import generate
from .retriever import Retriever


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("-k", type=int, default=4)
    ap.add_argument("--bm25", action="store_true", help="임베딩 없이 BM25만 사용")
    args = ap.parse_args()

    r = Retriever(use_embeddings=not args.bm25)
    hits = r.search(args.question, k=args.k)
    answer, backend = generate(args.question, hits)
    print(f"검색 방식: {r.mode} / 답변 생성: {backend}\n")
    print(answer)
    print("\n근거:")
    for n, (c, s) in enumerate(hits, start=1):
        print(f"  [{n}] {c.citation}  (score {s:.4f})")


if __name__ == "__main__":
    main()
