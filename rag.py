"""RAG: load, clean, chunk, embed, store, retrieve."""
import re
from functools import lru_cache
from pathlib import Path
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.tools import tool
from langchain_text_splitters import RecursiveCharacterTextSplitter
from schemas import Hit, SearchResult

KB = Path(__file__).parent / "knowledge_base"
CHUNK_SIZE, CHUNK_OVERLAP, TOP_K = 500, 80, 3

def clean(text: str) -> str:
    text = re.sub(r"[ \t]+", " ", text.replace("\r\n", "\n"))
    return re.sub(r"\n{3,}", "\n\n", text).strip()

def load_chunks(size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    docs = [Document(page_content=clean(p.read_text(encoding="utf-8")), metadata={"source": p.name})
            for p in sorted(KB.glob("*.md"))]
    chunks = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=overlap).split_documents(docs)
    for i, c in enumerate(chunks):
        c.metadata["chunk"] = i
    return chunks

def build_store(size=CHUNK_SIZE, overlap=CHUNK_OVERLAP, name="policies"):
    from langchain_huggingface import HuggingFaceEmbeddings
    emb = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    return Chroma.from_documents(load_chunks(size, overlap), emb, collection_name=name)

@lru_cache
def store():
    return build_store()

@tool
def search_policies(query: str) -> str:
    """Search company shipping policies. Write the query in English."""
    if not query.strip():
        return SearchResult(error="Empty query").model_dump_json()
    hits = store().similarity_search(query, k=TOP_K)
    return SearchResult(results=[
        Hit(source=f"{h.metadata['source']}#chunk{h.metadata['chunk']}", text=h.page_content)
        for h in hits]).model_dump_json()
