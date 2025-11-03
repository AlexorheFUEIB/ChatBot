import asyncio

from pydantic import BaseModel

from sto_chatbot.model.chat_history.chat_history import ChatHistory
from sto_chatbot.model.language import AnswerLanguage, UserLanguage
from sto_chatbot.model.response_consumption import LLMCallsLog

from .detect_domain import Domain, detect_domain
from .detect_language import detect_language
from .redirect_to_domain import redirect_to_domain


def determine_answer_language(
    user_query_language: UserLanguage, user_browser_language: UserLanguage | None
) -> AnswerLanguage:
    """
    Determine in which language the model should answer given the detected language.

    The logic is as follows:
        1. If the language of the user's messages could be determined, then use that.
        2. If not, and the user browser's request specifies a preferred language that is supported, use that.
        3. Otherwise, fall back to catalan.
    """
    if user_query_language is not UserLanguage.Unknown:
        return AnswerLanguage(user_query_language.value)
    elif (
        user_browser_language is not None
        and user_browser_language is not UserLanguage.Unknown
    ):
        return AnswerLanguage(user_browser_language.value)
    else:
        return AnswerLanguage.Ca


def answer_to_unrelated_domain(language: AnswerLanguage) -> str:
    match language:
        case AnswerLanguage.En:
            return """I have been unable to find content related to your question in our database."""
        case AnswerLanguage.Ca:
            return """He estat incapaç de trobar contingut relacionat a la vostra petició a la nostra base de dades."""
        case AnswerLanguage.Es:
            return """He sido incapaz de encontrar contenido relacionado a su petición en nuestra base de datos."""


class ChatbotAnswer(BaseModel):
    message: str
    language: AnswerLanguage
    domain: Domain
    metrics_log: LLMCallsLog


async def answer(
    message_history: ChatHistory,
    domain_information: str,
    user_browser_language: UserLanguage | None,
) -> ChatbotAnswer:
    language, domain = await asyncio.gather(
        detect_language(message_history),
        detect_domain(message_history, domain_information),
    )
    
    metrics_log = language.measures + domain.measures

    answer_language = determine_answer_language(language.result, user_browser_language)

    if domain.result is Domain.Unknown:
        message = answer_to_unrelated_domain(answer_language)
    else:
        response = await redirect_to_domain(
            message_history, domain.result.value, answer_language.value
        )
        message = response.result.content
        metrics_log = metrics_log + response.measures

    return ChatbotAnswer(
        message=message,
        language=answer_language,
        domain=domain.result,
        metrics_log=metrics_log,
    )
