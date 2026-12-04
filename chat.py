
import logging
from uuid import uuid4
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.qa_service import QAService

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api",
    tags=["StudentOnboard AI Chat"]
)

# One QA service instance for the application
qa_service = QAService()

# Development session history.
# This is in-memory and resets when the server restarts.
conversation_history = {}

MAX_HISTORY_MESSAGES = 12


class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=2000
    )

    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    success: bool
    reply: str
    session_id: str
    sources: list[dict] = Field(default_factory=list)


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    user_message = request.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid message."
        )

    session_id = (
        request.session_id
        or str(uuid4())
    )

    history = conversation_history.get(
        session_id,
        []
    )

    try:
        # Run the integrated RAG question-answering workflow
        result = qa_service.answer_question(
            question=user_message,
            history=history
        )

        reply = result["reply"]
        sources = result.get("sources", [])

        # Save conversation history
        history.append({
            "role": "user",
            "content": user_message
        })

        history.append({
            "role": "assistant",
            "content": reply
        })

        # Keep only the latest 12 messages
        conversation_history[session_id] = (
            history[-MAX_HISTORY_MESSAGES:]
        )

        return ChatResponse(
            success=True,
            reply=reply,
            session_id=session_id,
            sources=sources
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "StudentOnboard chat processing failed"
        )

        raise HTTPException(
            status_code=503,
            detail=(
                "The AI service is temporarily unavailable. "
                "Please try again."
            )
        )


@router.delete("/chat/{session_id}")
def clear_chat(session_id: str):

    conversation_history.pop(
        session_id,
        None
    )

    return {
        "success": True,
        "message": "Conversation history cleared."
    }
