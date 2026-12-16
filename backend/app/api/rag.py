from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import logging

from app.services.rag_service import (
    ingest_documents,
    search_documents,
    generate_rag_answer,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/rag", tags=["RAG"])


class SearchRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    top_k: int = Field(default=3, ge=1, le=10)


@router.post("/ingest")
def ingest():
    try:
        result = ingest_documents()
        return {
            "success": True,
            "message": "Documents ingested successfully",
            **result,
        }
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error


@router.post("/search")
def search(request: SearchRequest):
    try:
        results = search_documents(
            request.question,
            request.top_k,
        )

        return {
            "success": True,
            "question": request.question,
            "results": results,
        }
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Document search failed. Check the server logs.",
        ) from error

@router.post("/ask")
def ask_question(request: SearchRequest):
    try:
        result = generate_rag_answer(
            request.question,
            request.top_k,
        )

        return {
            "success": True,
            "question": request.question,
            **result,
        }

    except Exception as error:
        logger.exception("RAG answer generation failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate an answer. Check server logs.",
        ) from error