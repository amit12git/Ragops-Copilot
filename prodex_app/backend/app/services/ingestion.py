from __future__ import annotations

from app.config import settings
from app.models import FolderPaths
from app.services.chunking import simple_chunk
from app.services.embeddings import EmbeddingService
from app.services.file_loader import iter_files, read_text_file
from app.services.preanalysis import summarize_signals
from app.services.vector_store import PineconeStore


class IngestionService:
    def __init__(self) -> None:
        self.embeddings = EmbeddingService()
        self.store = PineconeStore()

    def ingest(self, paths: FolderPaths, namespace: str, clear_namespace: bool = False) -> dict:
        if clear_namespace:
            self.store.delete_namespace(namespace)

        sources = {
            "logs": paths.logs_path,
            "wiki": paths.wiki_path,
            "chat": paths.chat_path,
        }

        vectors = []
        total_files = 0
        raw_chunks: list[str] = []

        for source_type, root in sources.items():
            for file_path in iter_files(root):
                total_files += 1
                text = read_text_file(file_path)
                chunks = simple_chunk(text, settings.chunk_size, settings.chunk_overlap)
                if not chunks:
                    continue
                embeddings = self.embeddings.embed_texts(chunks)
                for offset, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                    raw_chunks.append(chunk)
                    vectors.append(
                        {
                            "id": self.store.stable_id(namespace, str(file_path), offset),
                            "values": embedding,
                            "metadata": {
                                "source_type": source_type,
                                "path": str(file_path),
                                "offset": offset,
                                "chunk_text": chunk,
                            },
                        }
                    )
        self.store.upsert(namespace=namespace, vectors=vectors)
        preanalysis = summarize_signals(raw_chunks)
        return {
            "namespace": namespace,
            "total_files": total_files,
            "total_chunks": len(vectors),
            "preanalysis": preanalysis,
        }
