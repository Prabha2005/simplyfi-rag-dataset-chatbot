"""Step 4: FAISS vector index with on-disk persistence."""
import hashlib
import json
from pathlib import Path

import faiss
import numpy as np


class VectorStore:
    INDEX_FILE = "faiss.index"
    META_FILE = "documents.json"

    def __init__(self):
        self.index = None
        self.documents = []

    @staticmethod
    def fingerprint(documents, model_name: str) -> str:
        """Hash of the documents + model, used to detect when the cached index is stale."""
        payload = json.dumps([d["text"] for d in documents] + [model_name])
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def build(self, embeddings: np.ndarray, documents):
        if len(embeddings) != len(documents):
            raise ValueError("Embeddings and documents must have the same length.")
        self.index = faiss.IndexFlatIP(embeddings.shape[1])  # exact cosine search (normalised vectors)
        self.index.add(embeddings)
        self.documents = list(documents)

    def search(self, query_vector: np.ndarray, k: int):
        k = min(k, self.index.ntotal)
        scores, ids = self.index.search(query_vector, k)
        return [(self.documents[i], float(s)) for s, i in zip(scores[0], ids[0]) if i != -1]

    def save(self, folder, fingerprint: str):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(folder / self.INDEX_FILE))
        (folder / self.META_FILE).write_text(
            json.dumps({"fingerprint": fingerprint, "documents": self.documents}), encoding="utf-8"
        )

    def load(self, folder, fingerprint: str) -> bool:
        """Load a cached index. Returns False if missing or built from different data."""
        folder = Path(folder)
        index_path, meta_path = folder / self.INDEX_FILE, folder / self.META_FILE
        if not (index_path.exists() and meta_path.exists()):
            return False
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if meta.get("fingerprint") != fingerprint:
            return False
        self.index = faiss.read_index(str(index_path))
        self.documents = meta["documents"]
        return True
