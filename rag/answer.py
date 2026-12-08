"""검색된 근거만으로 답변을 만듭니다.

답변 생성기는 아래 순서로 고릅니다.
1. Ollama (로컬 모델): PC에서 실행 중이면 사용. 데이터가 외부로 나가지 않음
   - OLLAMA_URL (기본 http://localhost:11434), OLLAMA_MODEL (기본 qwen2.5:7b)
2. Gemini API: GEMINI_API_KEY가 있으면 사용 (GEMINI_MODEL로 모델 변경)
3. 둘 다 없으면 근거 목록만 돌려줌
LLM_BACKEND=ollama|gemini|none 으로 강제로 고를 수도 있습니다.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from .ingest import Chunk

SYSTEM = """당신은 EVPN-VXLAN 실습 랩의 장애 대응 도우미입니다.
규칙:
1. 아래 [근거]에 있는 내용만으로 답합니다. 근거에 없으면 "실습 자료에서 찾지 못했습니다"라고 답합니다.
2. 문장마다 사용한 근거 번호를 [1], [2]처럼 붙입니다.
3. 확인 명령어가 근거에 있으면 그대로 보여줍니다.
4. 한국어로 짧고 단계별로 답합니다."""


def build_prompt(question: str, hits: list[tuple[Chunk, float]]) -> str:
    blocks = []
    for n, (c, _) in enumerate(hits, start=1):
        blocks.append(f"[{n}] 출처: {c.citation}\n{c.text}")
    return f"{SYSTEM}\n\n[근거]\n" + "\n\n".join(blocks) + f"\n\n[질문]\n{question}\n\n[답변]"


# ---------- 생성기 ----------
def _ollama_url() -> str:
    return os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")


def ollama_available(timeout: float = 1.5) -> bool:
    try:
        with urllib.request.urlopen(f"{_ollama_url()}/api/tags", timeout=timeout) as r:
            return r.status == 200
    except (urllib.error.URLError, OSError):
        return False


def _ollama_generate(prompt: str) -> str:
    body = json.dumps({
        "model": os.getenv("OLLAMA_MODEL", "qwen2.5:7b"),
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.2},
    }).encode()
    req = urllib.request.Request(f"{_ollama_url()}/api/generate", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read().decode()).get("response", "").strip()


def _gemini_generate(prompt: str) -> str:
    from google import genai

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    resp = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), contents=prompt)
    return (resp.text or "").strip()


def pick_backend() -> str:
    forced = os.getenv("LLM_BACKEND", "").lower()
    if forced in {"ollama", "gemini", "none"}:
        return forced
    if ollama_available():
        return "ollama"
    if os.getenv("GEMINI_API_KEY"):
        return "gemini"
    return "none"


def generate(question: str, hits: list[tuple[Chunk, float]]) -> tuple[str, str]:
    """(답변, 사용한 생성기 이름)을 돌려줍니다. 생성기를 못 쓰면 'none'."""
    if not hits:
        return "실습 자료에서 찾지 못했습니다.", "none"
    backend = pick_backend()
    prompt = build_prompt(question, hits)
    try:
        if backend == "ollama":
            return _ollama_generate(prompt), "ollama"
        if backend == "gemini":
            return _gemini_generate(prompt), "gemini"
    except Exception as e:  # 생성 실패 시 근거 목록으로 대체
        note = f"(답변 생성 실패: {e})"
    else:
        note = "(로컬 모델이나 API 키가 없어 검색 결과만 보여줍니다)"
    lines = [note] + [f"[{n}] {c.citation}" for n, (c, _) in enumerate(hits, start=1)]
    return "\n".join(lines), "none"
