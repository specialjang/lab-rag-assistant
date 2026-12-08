"""검색 품질 평가: python -m eval.run_eval
평가셋(eval/questions.yaml)의 질문마다 정답 근거가 상위 k개 안에 들어오는지 확인하고
hit@1, hit@3, MRR을 eval/report.md로 저장합니다."""
from __future__ import annotations

from pathlib import Path

import yaml

from rag.retriever import Retriever

ROOT = Path(__file__).resolve().parent.parent


def is_hit(chunk, item) -> bool:
    return chunk.source == item["source"] and item.get("section", "") in chunk.section


def evaluate(r: Retriever, items: list[dict], mode: str, k: int = 3) -> dict:
    rows, h1, hk, mrr = [], 0, 0, 0.0
    for it in items:
        hits = r.search(it["q"], k=10, mode=mode)
        rank = next((i + 1 for i, (c, _) in enumerate(hits) if is_hit(c, it)), None)
        h1 += rank == 1
        hk += rank is not None and rank <= k
        mrr += 1 / rank if rank else 0
        rows.append((it["q"], rank, hits[0][0].citation if hits else "-"))
    n = len(items)
    return {"mode": mode, "n": n, "hit@1": h1 / n, f"hit@{k}": hk / n, "mrr": mrr / n, "rows": rows}


def main() -> None:
    items = yaml.safe_load((ROOT / "eval/questions.yaml").read_text(encoding="utf-8"))
    r = Retriever(data_dir=ROOT / "data", use_embeddings=True, cache_dir=ROOT / ".index")
    modes = ["bm25"] + (["hybrid"] if r.mode == "hybrid" else [])
    lines = ["# 검색 평가 결과", "", f"질문 {len(items)}개, 정답 근거가 상위 3개 안에 있으면 hit", "",
             "| 방식 | hit@1 | hit@3 | MRR |", "|---|---|---|---|"]
    results = [evaluate(r, items, m) for m in modes]
    for res in results:
        lines.append(f"| {res['mode']} | {res['hit@1']:.2f} | {res['hit@3']:.2f} | {res['mrr']:.2f} |")
    for res in results:
        lines += ["", f"## {res['mode']} 질문별 결과", "", "| 질문 | 정답 순위 | 1위 근거 |", "|---|---|---|"]
        lines += [f"| {q} | {rank or '없음'} | {top} |" for q, rank, top in res["rows"]]
    report = "\n".join(lines) + "\n"
    (ROOT / "eval/report.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
