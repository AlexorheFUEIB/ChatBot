from pydantic import BaseModel, HttpUrl

from sto_chatbot.conversation.core import ChatbotAnswer


class ChatResponse(BaseModel):
    answer: ChatbotAnswer
    urls: list[HttpUrl]
    latency_seconds: float
