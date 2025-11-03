from abc import ABC
from typing import Literal, Self, final

from pydantic import BaseModel, model_validator


class ChatLengthException(Exception, ABC): ...


_MAX_MESSAGE_LENGTH = 7500


@final
class MessageExceedsLength(ChatLengthException): ...


@final
class ChatMessage(BaseModel):  # pyright: ignore[reportUninitializedInstanceVariable]
    role: Literal["agent", "user"]
    content: str

    @model_validator(mode="after")
    def validate_message_length(self) -> Self:
        if self.role == "user" and len(self.content) > _MAX_MESSAGE_LENGTH:
            raise MessageExceedsLength(
                f"User message exceeds maximum allowed length in characters. Max: {_MAX_MESSAGE_LENGTH}"
            )

        return self


type ChatHistory = list[ChatMessage]
