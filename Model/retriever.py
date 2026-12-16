"""Hybrid retrieval: ChromaDB vector search + BM25 keyword search, merged and re-ranked.

rank_score = vector similarity (0..1) + 0.5 x keyword score (0..1). A chunk found by both searches
rises to the top; a strong keyword match (Bangla text, exact names such as DESCO or BEFTN) is kept
even when the English-only embedding model misses it.
"""
import config

KEYWORD_WEIGHT = 0.5


def hybrid_search(question, top_k=None, vector_search=None, keyword_search=None):
    top_k = top_k or config.TOP_K
    if vector_search is None:
        from Model.vector_store import search_chunks as vector_search
    if keyword_search is None:
        from Model.keyword_search import get_index

        keyword_search = get_index().search
    vector_hits = vector_search(question)          # errors (knowledge base missing) are raised to the caller
    try:
        keyword_hits = keyword_search(question, top_k)
    except Exception:
        keyword_hits = []
    merged = {}
    for hit in vector_hits:
        merged[hit["chunk_id"]] = {**hit, "rank_score": hit.get("score") or 0}
    for hit in keyword_hits:
        bonus = KEYWORD_WEIGHT * (hit.get("score") or 0)
        if hit["chunk_id"] in merged:
            merged[hit["chunk_id"]]["rank_score"] += bonus
        else:
            merged[hit["chunk_id"]] = {**hit, "rank_score": bonus}
    ranked = sorted(merged.values(), key=lambda h: -h["rank_score"])
    for hit in ranked:
        hit["rank_score"] = round(hit["rank_score"], 3)
    return ranked[:top_k]
