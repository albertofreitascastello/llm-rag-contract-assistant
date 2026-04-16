from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    contractId: str = Field(..., min_length=1)
    question: str = Field(..., min_length=1)


class MatchItem(BaseModel):
    source: str
    contractId: str
    chunk: str
    distance: float | None = None


class SearchResponse(BaseModel):
    matches: list[MatchItem]


class HealthResponse(BaseModel):
    status: str
    indexedDocuments: int