from fastapi import FastAPI

from app.api.routes import router
from app.services.indexer import IndexerService

app = FastAPI(
    title="RAG Service - Contracts",
    version="2.0.0",
    description="Serviço modular de recuperação semântica para contratos.",
)

app.include_router(router)
indexer = IndexerService()


@app.on_event("startup")
def startup_event() -> None:
    indexer.index_documents()