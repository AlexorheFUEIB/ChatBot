from typing import final
from pydantic import BaseModel, field_validator

from sto_chatbot.model.chat_history import ChatHistory, ChatLengthException

_MAX_CONVERSATION_MESSAGES = 100

@final
class ConversationTooLong(ChatLengthException): ...

class ChatRequest(BaseModel):
    """Requests to the API should be POST requests with this as a body"""
    chat: ChatHistory

    @field_validator("chat", mode="after")
    @classmethod
    def validate_chat_length(cls, chat: ChatHistory) -> ChatHistory:
        if len(chat) > _MAX_CONVERSATION_MESSAGES:
            raise ConversationTooLong(f"Conversation exceeds maximum allowed number of messages. Max: {_MAX_CONVERSATION_MESSAGES}")

        return chat
