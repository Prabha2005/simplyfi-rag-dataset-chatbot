"""Step 5: top-k retrieval with a similarity threshold."""
from src.config import SIMILARITY_THRESHOLD, TOP_K


class Retriever:
    def __init__(self, embedder, store, top_k: int = TOP_K, threshold: float = SIMILARITY_THRESHOLD):
        self.embedder = embedder
        self.store = store
        self.top_k = top_k
        self.threshold = threshold

    def retrieve(self, query: str, top_k=None, threshold=None):
        """Return (all_hits, relevant_hits). Each hit is a document dict plus a 'score'.

        relevant_hits are the only records that may be sent to the LLM.
        """
        top_k = top_k or self.top_k
        threshold = self.threshold if threshold is None else threshold

        query_vec = self.embedder.encode([query])
        hits = self.store.search(query_vec, top_k)

        all_hits = []
        for doc, score in hits:
            hit = dict(doc)
            hit["score"] = round(score, 4)
            hit["used_in_prompt"] = score >= threshold
            all_hits.append(hit)

        relevant = [h for h in all_hits if h["used_in_prompt"]]
        return all_hits, relevant
