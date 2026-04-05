from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models import (
    AnalysisRequest,
    IngestionRequest,
    SearchRequest,
    ToolExecutionRequest,
)
from app.services.cache import RedisCache
from app.services.ingestion import IngestionService
from app.services.llm import LLMService
from app.services.retrieval import RetrievalService
from app.services.tool_executor import ToolExecutor

app = FastAPI(title=settings.app_name)
cache = RedisCache()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "app": settings.app_name}


@app.post("/api/ingest")
def ingest(request: IngestionRequest) -> dict:
    service = IngestionService()
    result = service.ingest(request.paths, request.namespace, request.clear_namespace)
    cache.set_json(f"preanalysis:{request.namespace}", result["preanalysis"], ttl_seconds=7200)
    return result


@app.post("/api/search")
def search(request: SearchRequest) -> dict:
    service = RetrievalService()
    hits = service.search(request.namespace, request.query, request.top_k)
    return {"hits": [hit.model_dump() for hit in hits]}


@app.post("/api/analyze")
def analyze(request: AnalysisRequest) -> dict:
    retrieval = RetrievalService()
    hits = retrieval.search(request.namespace, request.query, top_k=8)
    if not hits:
        raise HTTPException(status_code=404, detail="No relevant context found in vector store")

    preanalysis = cache.get_json(f"preanalysis:{request.namespace}") or {}
    llm = LLMService()
    analysis = llm.analyze(
        query=request.query,
        preanalysis=preanalysis,
        retrieved_context=[
            {
                "source_type": hit.source_type.value,
                "path": hit.path,
                "score": hit.score,
                "text": hit.chunk_text,
            }
            for hit in hits
        ],
    )
    return {
        "analysis": analysis.model_dump(),
        "retrieved_hits": [hit.model_dump() for hit in hits],
        "preanalysis": preanalysis,
    }


@app.post("/api/tools/execute")
async def execute_tool(request: ToolExecutionRequest) -> dict:
    executor = ToolExecutor()
    result = await executor.execute(request.tool_name, request.parameters)
    return result.model_dump()
