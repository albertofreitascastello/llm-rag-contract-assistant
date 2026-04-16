from typing import Any

import chromadb

from app.core.config import get_settings


class ChromaRepository:
    def __init__(self) -> None:
        settings = get_settings()
        self.client = chromadb.PersistentClient(path=settings.chroma_path)
        self.collection = self.client.get_or_create_collection(
            name=settings.collection_name
        )

    def count(self) -> int:
        return self.collection.count()

    def get_existing_ids(self) -> set[str]:
        existing = self.collection.get(include=[])
        return set(existing.get("ids", []))

    def add(
        self,
        ids: list[str],
        documents: list[str],
        metadatas: list[dict[str, Any]],
        embeddings: list[list[float]],
    ) -> None:
        self.collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings,
        )

    def query(
        self,
        query_embedding: list[float],
        contract_id: str,
        top_k: int,
    ) -> dict[str, Any]:
        return self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where={"contractId": contract_id},
            include=["documents", "metadatas", "distances"],
        )