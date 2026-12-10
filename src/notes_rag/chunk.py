"""Split Markdown into heading-scoped chunks of roughly MAX_TOKENS tokens."""

from dataclasses import dataclass

from markdown_it import MarkdownIt

MAX_TOKENS = 400


@dataclass
class Chunk:
    path: str
    heading: str
    text: str


def _approx_tokens(text: str) -> int:
    return len(text) // 4


def chunk_file(path: str, source: str) -> list[Chunk]:
    md = MarkdownIt()
    chunks: list[Chunk] = []
    heading = "(top)"
    buf: list[str] = []
    lines = source.splitlines()

    def flush() -> None:
        text = "\n".join(buf).strip()
        if text:
            chunks.append(Chunk(path, heading, text))
        buf.clear()

    for tok in md.parse(source):
        if tok.type == "heading_open" and tok.map:
            flush()
            heading = lines[tok.map[0]].lstrip("# ").strip()
        elif tok.map and tok.type.endswith("_open") and tok.level == 0:
            buf.extend(lines[tok.map[0] : tok.map[1]])
            if _approx_tokens("\n".join(buf)) > MAX_TOKENS:
                flush()
    flush()
    return chunks
