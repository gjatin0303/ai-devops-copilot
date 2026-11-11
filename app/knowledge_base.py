"""Vector-based retrieval over internal DevOps documentation.

Problem: a generic LLM doesn't know OUR standards (naming, tagging, which
regions, how our Jenkins agents are set up). We embed our internal docs into a
FAISS vector index and retrieve the most relevant chunks for every question.
"""
from __future__ import annotations

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from app.config import EMBEDDING_MODEL, INDEX_DIR, KNOWLEDGE_DIR

_store: FAISS | None = None


def load_docs() -> list[Document]:
    # Split by markdown headers first so each chunk is one coherent topic,
    # then by size so no chunk is too big for retrieval.
    header_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=[("#", "h1"), ("##", "h2")])
    size_splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    chunks: list[Document] = []
    for path in sorted(KNOWLEDGE_DIR.glob("**/*.md")):
        for section in header_splitter.split_text(path.read_text()):
            section.metadata["source"] = path.name
            chunks.extend(size_splitter.split_documents([section]))
    return chunks


def get_store(rebuild: bool = False) -> FAISS:
    global _store
    if _store is not None and not rebuild:
        return _store
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
    if not rebuild and (INDEX_DIR / "index.faiss").exists():
        _store = FAISS.load_local(str(INDEX_DIR), embeddings, allow_dangerous_deserialization=True)
    else:
        _store = FAISS.from_documents(load_docs(), embeddings)
        _store.save_local(str(INDEX_DIR))
    return _store


def retrieve(query: str, k: int = 4) -> str:
    docs = get_store().similarity_search(query, k=k)
    return "\n\n".join(f"[source: {d.metadata.get('source')}]\n{d.page_content}" for d in docs)
