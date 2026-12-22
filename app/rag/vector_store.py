import chromadb
import re
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder
_reranker : CrossEncoder | None = None
def _get_reranker() -> CrossEncoder:
    global _reranker
    if _reranker is None:
        _reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
    return _reranker
def get_collection(
        collection_name: str = "tracemind_code",
        persist_dir: str = "chroma_db",
):
    """Return a persistent ChromaDB collection."""
    client = chromadb.PersistentClient(path=persist_dir)
    return client.get_or_create_collection(name=collection_name)

def _sanitize_metadata(metadata: dict) -> dict:
    """ChromaDB metadata only allows str, int, float, or bool (no None)."""
    return {
        key: ("" if value is None else value)
        for key, value in metadata.items()
    }
def index_code_chunks(
        chunks:list[dict],
        collection_name: str = "tracemind_code",
        persist_dir:  str = "chroma_db",
)-> int:
    """upsert normalized code chunks into Chromadb. returns number indexed"""
    if not chunks:
        return 0
    collection = get_collection(collection_name,persist_dir)
    collection.upsert(
        ids = [c["chunk_id"]for c in chunks],
        documents=[c["content"]for c in chunks],
        metadatas=[_sanitize_metadata(c["metadata"])for c in chunks],
    )
    return len(chunks)
def search_code(
        query: str,
        n_results: int = 3,
        collection_name: str = "tracemind_code",
        persist_dir: str = "chroma_db",
        service_name: str|None = None
)-> list[dict]:
    """search for relevant code chunks and return clean, db agnostic dicts"""
    collection = get_collection(collection_name,persist_dir)
    where_filter = {"service_name": service_name} if service_name else None
    results = collection.query(
        query_texts=[query],
        n_results=n_results,
        where=where_filter
    )
    matches = []
    ids = results["ids"][0]
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    distances = results["distances"][0]
    for chunk_id, doc,meta, dist in zip(ids,docs,metas,distances):
        matches.append({
            "chunk_id": chunk_id,
            "content": doc,
            "metadata": meta,
            "distance": dist,
        })
    return matches

def _tokenize(text: str) -> list[str]:
     """Split code/query into lowercase word tokens for BM25."""
     return re.findall(r"\w+",text.lower())

def hybrid_search_code(
        query:str,
        n_results: int = 3,
        collection_name: str = "tracemind_code",
        persist_dir: str = "chroma_db",
        service_name: str|None = None
)-> list[dict]:
    "combine vectorserach + bm25 using rrp (reciprocal rank fusion)"
    collection = get_collection(collection_name, persist_dir)
    where_filter = {"service_name": service_name} if service_name else None
    all_data = collection.get(where=where_filter,include=["documents", "metadatas"])
    if not all_data["ids"]:
        return []
    #1 vector serch
    vector_matches = search_code(
        query = query,
        n_results=min(max(n_results*2,5), len(all_data["ids"])),
        collection_name=collection_name,
        persist_dir=persist_dir
    )
    #2 bm25 keyword search
    tokenized_docs = [_tokenize(doc) for doc in all_data["documents"]]
    bm25 = BM25Okapi(tokenized_docs)
    bm25_scores = bm25.get_scores(_tokenize(query))

    bm25_ranked = sorted(
        zip(all_data["ids"], all_data["documents"], all_data["metadatas"],bm25_scores),
        key=lambda x: x[3],
        reverse=True
    )
    # 3. Reciprocal Rank Fusion (RRF)
    rrf_scores: dict[str, float] = {}
    items_by_id: dict[str, dict] = {}

    for rank, m in enumerate(vector_matches, start=1):
        cid = m['chunk_id']
        rrf_scores[cid] = rrf_scores.get(cid,0.0) + 1.0/(60+rank)
        items_by_id[cid] = m
    for rank, (cid,doc,meta,_) in enumerate(bm25_ranked[:max(n_results*2,5)], start=1):
        rrf_scores[cid] = rrf_scores.get(cid,0.0)+1.0/(60+rank)
        if cid not in items_by_id:
            items_by_id[cid] = {
                "chunk_id": cid,
                "content": doc,
                "metadata": meta,
                "distance": 0.0,
            }
        ranked_ids = sorted(rrf_scores, key=lambda cid: rrf_scores[cid], reverse=True)
        results = []
        for cid in ranked_ids[:n_results]:
            item = items_by_id[cid]
            item["rrf_score"] = round(rrf_scores[cid],4)
            results.append(item)
    return results

def rerank_chunks(query: str, matches: list[dict], top_k: int = 3)->list[dict]:
    """Rerank retrieved code chunks using a Cross-Encoder."""
    if not matches:
        return []
    reranker = _get_reranker()
    pairs = [(query, m["content"]) for m in matches]
    print("/n +++++++pairs+++++++++/n",pairs)
    scores = reranker.predict(pairs)
    for match,score in zip(matches,scores):
        match["rerank_score"] = round(float(score),4)
    res = sorted(matches, key=lambda m:m["rerank_score"], reverse=True)[:top_k]
    print("/n +++++++reranker matches+++++++++/n",res)
    return res