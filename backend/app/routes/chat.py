from fastapi import APIRouter
from pydantic import BaseModel

from app.controllers import chat_controller
from app.services.chat_service import HistoryTurn

router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatHistoryTurn(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    question: str
    history: list[ChatHistoryTurn] = []


@router.post("")
async def chat(request: ChatRequest) -> dict:
    history = [HistoryTurn(role=t.role, content=t.content) for t in request.history]
    return chat_controller.chat(request.question, history)
