"""문서를 검색 단위(chunk)로 나눕니다.

- Markdown: 제목(#) 단위로 나누고, 긴 구간은 빈 줄 기준으로 다시 나눔
- 실습 결과(.txt): verify.sh 출력의 '### [노드] 설명' 블록 단위
- 설정 파일(.conf, .yml): 파일 하나를 한 덩어리로
모든 chunk는 출처(파일 경로, 구간 제목, 줄 번호)를 함께 가집니다.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from pathlib import Path

MAX_CHARS = 900
MIN_CHARS = 20   # '### 복구'처럼 내용 없는 조각은 버림
TEXT_SUFFIXES = {".md", ".txt", ".conf", ".yml", ".yaml"}


@dataclass
class Chunk:
    id: str
    source: str        # data/ 기준 상대 경로
    section: str       # 제목 경로 또는 블록 제목
    start_line: int    # 1부터 시작
    end_line: int
    text: str

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def citation(self) -> str:
        return f"{self.source} > {self.section} (L{self.start_line}-{self.end_line})"


def _split_long(lines: list[str], start: int) -> list[tuple[int, int, str]]:
    """빈 줄을 경계로 MAX_CHARS 안쪽 조각으로 나눕니다. (시작줄, 끝줄, 본문)"""
    pieces, buf, buf_start = [], [], start
    for i, line in enumerate(lines):
        lineno = start + i
        if not buf:
            buf_start = lineno
        buf.append(line)
        size = sum(len(x) + 1 for x in buf)
        if (line.strip() == "" and size >= MAX_CHARS // 2) or size >= MAX_CHARS:
            pieces.append((buf_start, lineno, "\n".join(buf).strip()))
            buf = []
    if buf:
        pieces.append((buf_start, start + len(lines) - 1, "\n".join(buf).strip()))
    return [p for p in pieces if p[2]]


def _chunk_markdown(rel: str, lines: list[str]) -> list[Chunk]:
    chunks: list[Chunk] = []
    heads: list[str] = []
    sec_start, sec_lines = 1, []

    def flush():
        if not sec_lines:
            return
        section = " > ".join(heads) or Path(rel).name
        for a, b, body in _split_long(sec_lines, sec_start):
            chunks.append(Chunk(f"{rel}#L{a}", rel, section, a, b, body))

    in_code = False
    for i, line in enumerate(lines, start=1):
        if line.startswith("```"):
            in_code = not in_code
        m = None if in_code else re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            flush()
            level = len(m.group(1))
            heads = heads[: level - 1] + [m.group(2).strip()]
            sec_start, sec_lines = i, [line]
        else:
            if not sec_lines:
                sec_start = i
            sec_lines.append(line)
    flush()
    return chunks


def _chunk_result(rel: str, lines: list[str]) -> list[Chunk]:
    chunks, title, start, buf = [], Path(rel).stem, 1, []
    for i, line in enumerate(lines, start=1):
        if line.startswith("### "):
            if "".join(buf).strip():
                chunks.append(Chunk(f"{rel}#L{start}", rel, title, start, i - 1, "\n".join(buf).strip()))
            title, start, buf = line[4:].strip(), i, [line]
        else:
            buf.append(line)
    if "".join(buf).strip():
        chunks.append(Chunk(f"{rel}#L{start}", rel, title, start, len(lines), "\n".join(buf).strip()))
    return chunks


def load_chunks(data_dir: str | Path = "data") -> list[Chunk]:
    data_dir = Path(data_dir)
    out: list[Chunk] = []
    for path in sorted(data_dir.rglob("*")):
        if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
            continue
        rel = path.relative_to(data_dir).as_posix()
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        if path.suffix == ".md":
            out += _chunk_markdown(rel, lines)
        elif path.suffix == ".txt":
            out += _chunk_result(rel, lines)
        else:
            body = "\n".join(lines).strip()
            if body:
                out.append(Chunk(f"{rel}#L1", rel, path.name, 1, len(lines), body))
    return [c for c in out if len(c.text) >= MIN_CHARS]
