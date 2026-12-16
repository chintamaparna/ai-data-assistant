
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.assistant_service import answer_question

router = APIRouter(
    prefix="/api/assistant",
    tags=["Assistant"],
)


class AssistantRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


@router.post("/ask")
def ask_assistant(request: AssistantRequest):
    try:
        result = answer_question(request.question)

        return {
            "success": True,
            "question": request.question,
            **result,
        }

    except Exception as error:
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error
