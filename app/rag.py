"""Index the policy docs in Chroma and expose a search tool."""
from pathlib import Path
from functools import lru_cache
import chromadb
from langchain_core.tools import tool

@lru_cache
def store():
    # Chroma's default local embedding model: free, downloads on first use
    col = chromadb.EphemeralClient().get_or_create_collection("policies")
    texts, ids, meta = [], [], []
    for f in sorted(Path("docs").glob("*.md")):
        title, *parts = f.read_text().strip().split("\n\n")
        head, _, first = title.partition("\n")
        for i, p in enumerate([first, *parts]):
            texts.append(f"{head}: {p}")
            ids.append(f"{f.name}-{i}")
            meta.append({"source": f.name})
    col.add(ids=ids, documents=texts, metadatas=meta)
    return col

@tool
def search_policy(query: str) -> str:
    """Search HR and IT policy documents."""
    r = store().query(query_texts=[query], n_results=3)
    return "\n".join(f"[source: {m['source']}] {d}"
                     for d, m in zip(r["documents"][0], r["metadatas"][0]))
