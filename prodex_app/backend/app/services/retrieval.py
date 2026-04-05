from __future__ import annotations

from app.models import SearchHit, SourceType
from app.services.embeddings import EmbeddingService
from app.services.vector_store import PineconeStore


class RetrievalService:
    def __init__(self) -> None:
        self.embeddings = EmbeddingService()
        self.store = PineconeStore()

    def search(self, namespace: str, query: str, top_k: int) -> list[SearchHit]:
        vector = self.embeddings.embed_query(query)
        matches = self.store.query(namespace=namespace, vector=vector, top_k=top_k)
        hits: list[SearchHit] = []
        for match in matches:
            metadata = match.get("metadata", {}) if isinstance(match, dict) else getattr(match, "metadata", {})
            hit = SearchHit(
                id=(match.get("id") if isinstance(match, dict) else getattr(match, "id", "")),
                score=float(match.get("score") if isinstance(match, dict) else getattr(match, "score", 0.0)),
                source_type=SourceType(metadata.get("source_type", "logs")),
                path=metadata.get("path", ""),
                chunk_text=metadata.get("chunk_text", ""),
                metadata=metadata,
            )
            hits.append(hit)
        return hits
