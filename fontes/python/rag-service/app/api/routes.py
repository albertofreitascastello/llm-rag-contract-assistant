from fastapi import APIRouter, HTTPException

from app.repositories.chroma_repository import ChromaRepository
from app.schemas.rag import HealthResponse, SearchRequest, SearchResponse
from app.services.search import SearchService

router = APIRouter()
search_service = SearchService()
repo = ChromaRepository()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        indexedDocuments=repo.count(),
    )


@router.post("/rag/search", response_model=SearchResponse)
def rag_search(request: SearchRequest) -> SearchResponse:
    response = search_service.search(
        contract_id=request.contractId,
        question=request.question,
    )

    if not response.matches:
        raise HTTPException(
            status_code=404,
            detail=f"Nenhum contexto encontrado para contractId={request.contractId}",
        )

    return response