"""
Core AI / semantic search implementation.

Design (deliberately NOT calling an external LLM API for embeddings, per the
assignment's "core logic must be implemented" requirement):

  1. TF-IDF vectorizes every document chunk (sparse, high-dimensional).
  2. Truncated SVD (a from-scratch-fittable Latent Semantic Analysis step)
     projects those sparse vectors into a dense, fixed-size embedding space.
     This is the actual "text -> embedding" step.
  3. Embeddings are L2-normalized and stored in a FAISS IndexFlatIP, so an
     inner-product search over normalized vectors is equivalent to cosine
     similarity search.
  4. A query is embedded through the SAME fitted vectorizer + SVD and
     searched against the FAISS index to retrieve the closest chunks.

The index is rebuilt (re-fit) whenever a document is uploaded. This is an
intentional MVP simplification appropriate for a 1.5-day build — see
README "Known simplifications" for how to make this incremental / persistent
in a production version.
"""
from __future__ import annotations

import threading
from typing import List, Tuple

import numpy as np
import faiss
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize


class EmbeddingService:
    def __init__(self, max_dimensions: int = 128):
        self.max_dimensions = max_dimensions
        self.vectorizer: TfidfVectorizer | None = None
        self.svd: TruncatedSVD | None = None
        self.index: faiss.Index | None = None
        self.dimension: int = 0
        self.is_fitted: bool = False
        self._lock = threading.Lock()

    def rebuild(self, chunk_texts: List[str]) -> None:
        """Re-fit the vectorizer/SVD and rebuild the FAISS index from scratch."""
        with self._lock:
            if not chunk_texts:
                self.vectorizer = None
                self.svd = None
                self.index = None
                self.is_fitted = False
                return

            self.vectorizer = TfidfVectorizer(
                stop_words="english",
                max_features=20000,
                ngram_range=(1, 2),
            )
            tfidf_matrix = self.vectorizer.fit_transform(chunk_texts)

            n_components = min(self.max_dimensions, max(2, min(tfidf_matrix.shape) - 1))
            self.svd = TruncatedSVD(n_components=n_components, random_state=42)
            dense = self.svd.fit_transform(tfidf_matrix)
            dense = normalize(dense, norm="l2", axis=1).astype("float32")

            self.dimension = dense.shape[1]
            self.index = faiss.IndexFlatIP(self.dimension)
            self.index.add(dense)
            self.is_fitted = True

    def embed_query(self, query: str) -> np.ndarray | None:
        if not self.is_fitted or self.vectorizer is None or self.svd is None:
            return None
        vec = self.vectorizer.transform([query])
        dense = self.svd.transform(vec)
        dense = normalize(dense, norm="l2", axis=1).astype("float32")
        return dense

    def search(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        """Returns list of (vector_index, similarity_score), best first."""
        if not self.is_fitted or self.index is None:
            return []
        query_vec = self.embed_query(query)
        if query_vec is None:
            return []
        top_k = min(top_k, self.index.ntotal)
        if top_k == 0:
            return []
        scores, indices = self.index.search(query_vec, top_k)
        results = []
        for idx, score in zip(indices[0], scores[0]):
            if idx == -1:
                continue
            results.append((int(idx), float(score)))
        return results


# Module-level singleton used across the app (simple for an MVP; see README).
embedding_service = EmbeddingService()
