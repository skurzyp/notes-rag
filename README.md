# notes-rag

Ask questions about your own Markdown notes, answered by a local LLM. Nothing leaves your machine.

```bash
notes-rag index ~/notes        # chunk and embed every .md file
notes-rag ask "what did I decide about the backup setup?"
```

## How it works

1. **Index:** every Markdown file is split on headings into chunks of about 400 tokens, embedded with a local embedding model through Ollama, and stored in a SQLite file with `sqlite-vec`.
2. **Ask:** the question is embedded the same way, the 6 closest chunks are pulled by cosine distance, and a local chat model answers from them, citing the note and heading each fact came from.

Re-indexing only touches files whose modification time changed.

## Setup

```bash
ollama pull nomic-embed-text
ollama pull llama3.1:8b
uv tool install .
```

Models are set in `~/.config/notes-rag/config.toml`.

## Known gaps

- Retrieval is vector-only, so exact names, acronyms and error codes are often missed: asking about "NAS" or "ERR_SSL_PROTOCOL" pulls chunks that are merely about storage or networking. `ask --debug` shows the distances.
- No reranking: the 6 chunks go to the model as they come
- Answers can't follow `[[wiki links]]` between notes

## Next

Retrieval quality. Exact-term misses are the most common bad answer in my own use.
