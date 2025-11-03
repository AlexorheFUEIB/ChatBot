import time
from typing import Annotated

from fastapi import Header, Request

from sto_chatbot.api.model.chat import ChatHeader, ChatRequest, ChatResponse
from sto_chatbot.conversation.core import answer
from sto_chatbot.domain import domain_info
from .app import app, limiter


@app.post("/chat")
@limiter.limit("5/minute")  # pyright: ignore[reportUntypedFunctionDecorator, reportUnknownMemberType]
async def anwer_chat(
    request: Request, chat_request: ChatRequest, header: Annotated[ChatHeader, Header()]  # pyright: ignore[reportUnusedParameter]
) -> ChatResponse:
    start_time_s = time.time()
    chatbot_answer = await answer(
        message_history=chat_request.chat,
        user_browser_language=header.browser_lang,
        domain_information=domain_info.get_domains_and_descriptions(),
    )

    url = domain_info.get_urls(chatbot_answer.domain, chatbot_answer.language)
    return ChatResponse(
        answer=chatbot_answer,
        urls=[url] if url else [],
        latency_seconds=time.time() - start_time_s
    )
