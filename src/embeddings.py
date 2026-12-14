"""Step 3: Sentence Transformers embeddings."""
import numpy as np

from src.config import EMBEDDING_MODEL


class Embedder:
    """Wraps a Sentence Transformers model. The same instance embeds documents AND queries."""

    def __init__(self, model_name: str = EMBEDDING_MODEL):
        from sentence_transformers import SentenceTransformer

        self.model_name = model_name
        self.model = SentenceTransformer(model_name)

    def encode(self, texts):
        vectors = self.model.encode(
            list(texts),
            normalize_embeddings=True,  # unit vectors -> inner product == cosine similarity
            show_progress_bar=False,
            convert_to_numpy=True,
        )
        return np.asarray(vectors, dtype="float32")
