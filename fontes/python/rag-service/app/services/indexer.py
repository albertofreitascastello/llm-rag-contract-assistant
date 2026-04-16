import glob
import os
import re

from app.core.config import get_settings
from app.repositories.chroma_repository import ChromaRepository
from app.services.chunking import chunk_text
from app.services.embeddings import EmbeddingService


class IndexerService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.repo = ChromaRepository()
        self.embedding_service = EmbeddingService()

    @staticmethod
    def extract_contract_id(filename: str) -> str:
        match = re.search(r"contract_(.+?)\.txt$", os.path.basename(filename))
        if not match:
            raise ValueError(f"Nome de arquivo inválido: {filename}")
        return match.group(1)

    def index_documents(self) -> int:
        files = sorted(glob.glob(os.path.join(self.settings.documents_dir, "*.txt")))
        if not files:
            return self.repo.count()

        existing_ids = self.repo.get_existing_ids()

        ids: list[str] = []
        docs: list[str] = []
        metadatas: list[dict] = []

        for file_path in files:
            contract_id = self.extract_contract_id(file_path)

            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            chunks = chunk_text(
                text=content,
                chunk_size=self.settings.chunk_size,
                overlap=self.settings.chunk_overlap,
            )

            for idx, chunk in enumerate(chunks):
                chunk_id = f"{contract_id}-chunk-{idx}"
                if chunk_id in existing_ids:
                    continue

                ids.append(chunk_id)
                docs.append(chunk)
                metadatas.append(
                    {
                        "contractId": contract_id,
                        "source": os.path.basename(file_path),
                        "chunkIndex": idx,
                    }
                )

        if not ids:
            return self.repo.count()

        embeddings = self.embedding_service.embed_texts(docs)
        self.repo.add(ids=ids, documents=docs, metadatas=metadatas, embeddings=embeddings)

        return self.repo.count()