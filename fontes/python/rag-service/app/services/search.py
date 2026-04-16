from app.core.config import get_settings
from app.repositories.chroma_repository import ChromaRepository
from app.schemas.rag import MatchItem, SearchResponse
from app.services.embeddings import EmbeddingService


class SearchService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.repo = ChromaRepository()
        self.embedding_service = EmbeddingService()

    def search(self, contract_id: str, question: str) -> SearchResponse:
        question_embedding = self.embedding_service.embed_texts([question])[0]

        results = self.repo.query(
            query_embedding=question_embedding,
            contract_id=contract_id,
            top_k=self.settings.top_k,
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        matches: list[MatchItem] = []
        for doc, metadata, distance in zip(documents, metadatas, distances):
            matches.append(
                MatchItem(
                    source=metadata.get("source", "unknown"),
                    contractId=metadata.get("contractId", contract_id),
                    chunk=doc,
                    distance=distance,
                )
            )

        return SearchResponse(matches=matches)