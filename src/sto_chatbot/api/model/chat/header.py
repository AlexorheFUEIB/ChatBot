from typing import final
from pydantic import BaseModel, ConfigDict, Field, field_validator

from sto_chatbot.api.logic.session_id import SessionIDStatus
from sto_chatbot.model.language.user_language import UserLanguage


@final
class ChatHeader(BaseModel):  # pyright: ignore[reportUninitializedInstanceVariable]
    model_config = ConfigDict(frozen=True)
    session_id: str
    browser_lang: UserLanguage = Field(
        default=UserLanguage.Unknown,
        examples=["ca", "englIsh", "SPANISH"]
    )

    @field_validator("browser_lang", mode="before")
    @classmethod
    def coerce_browser_lang(cls, browser_lang: str) -> UserLanguage:
        return UserLanguage.from_str(browser_lang)

    @field_validator("session_id", mode="after")
    @classmethod
    def validate_session_id(cls, session_id: str) -> str:
        SessionIDStatus.from_str(session_id).assert_ok()

        return session_id
