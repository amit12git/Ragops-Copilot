from __future__ import annotations

import hashlib
from typing import Any

from app.config import settings

try:
    from pinecone import Pinecone
except Exception:  # pragma: no cover
    Pinecone = None


class PineconeStore:
    def __init__(self) -> None:
        self._enabled = bool(settings.pinecone_api_key and Pinecone)
        self.index = None
        if self._enabled:
            pc = Pinecone(api_key=settings.pinecone_api_key)
            self.index = pc.Index(settings.pinecone_index_name)

    @property
    def enabled(self) -> bool:
        return self._enabled

    def stable_id(self, namespace: str, path: str, offset: int) -> str:
        raw = f"{namespace}:{path}:{offset}".encode()
        return hashlib.sha256(raw).hexdigest()

    def upsert(self, namespace: str, vectors: list[dict[str, Any]]) -> None:
        if not self.index:
            return
        self.index.upsert(vectors=vectors, namespace=namespace)

    def query(self, namespace: str, vector: list[float], top_k: int) -> list[dict[str, Any]]:
        if not self.index:
            return []
        result = self.index.query(namespace=namespace, vector=vector, top_k=top_k, include_metadata=True)
        return result.get("matches", []) if isinstance(result, dict) else getattr(result, "matches", [])

    def delete_namespace(self, namespace: str) -> None:
        if self.index:
            self.index.delete(delete_all=True, namespace=namespace)
