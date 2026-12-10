"""notes-rag: index Markdown notes and ask questions about them with a local LLM."""

from pathlib import Path

import ollama
import typer

from . import store
from .chunk import chunk_file

app = typer.Typer(add_completion=False)
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "llama3.1:8b"

PROMPT = """Answer the question using only the notes below. Cite each fact as (file › heading).
If the notes don't contain the answer, say so.

{context}

Question: {question}"""


def embed(text: str) -> list[float]:
    return ollama.embeddings(model=EMBED_MODEL, prompt=text)["embedding"]


@app.command()
def index(folder: Path) -> None:
    """Chunk and embed every changed .md file under FOLDER."""
    db = store.connect()
    for path in folder.rglob("*.md"):
        mtime = path.stat().st_mtime
        row = db.execute("SELECT mtime FROM files WHERE path = ?", (str(path),)).fetchone()
        if row and row[0] == mtime:
            continue
        db.execute("DELETE FROM chunks WHERE path = ?", (str(path),))
        for c in chunk_file(str(path), path.read_text()):
            cur = db.execute(
                "INSERT INTO chunks (path, heading, text) VALUES (?, ?, ?)", (c.path, c.heading, c.text)
            )
            db.execute("INSERT INTO vec (rowid, embedding) VALUES (?, ?)", (cur.lastrowid, store.pack(embed(c.text))))
        db.execute("INSERT OR REPLACE INTO files VALUES (?, ?)", (str(path), mtime))
        db.commit()
        typer.echo(f"indexed {path}")


@app.command()
def ask(question: str, debug: bool = typer.Option(False, help="Print the retrieved chunks and distances")) -> None:
    """Answer QUESTION from the indexed notes."""
    db = store.connect()
    hits = store.nearest(db, embed(question))
    if debug:
        for p, h, _, d in hits:
            typer.echo(f"{d:.3f}  {Path(p).name} › {h}", err=True)
    context = "\n\n".join(f"[{Path(p).name} › {h}]\n{t}" for p, h, t, _ in hits)
    reply = ollama.chat(model=CHAT_MODEL, messages=[{"role": "user", "content": PROMPT.format(context=context, question=question)}])
    typer.echo(reply["message"]["content"])


if __name__ == "__main__":
    app()
