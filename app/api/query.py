# Query API endpoint placeholder
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.rag import run_rag

router = APIRouter(prefix="/query", tags=["query"])


class QueryRequest(BaseModel):
    question: str
    userId: str


@router.post("", status_code=200)
async def query_knowledge_base(payload: QueryRequest):
    """
    RAG query endpoint.
    Called by Node's POST /api/mybrain/query (which extracts userId from JWT).
    Runs vector search filtered by userId, then generates an answer with Gemini.
    """
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    if not payload.userId.strip():
        raise HTTPException(status_code=400, detail="userId is required.")

    result = await run_rag(payload.question, payload.userId)

    return {
        "answer": result["answer"],
        "sources": result["sources"],
    }