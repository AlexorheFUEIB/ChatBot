from collections.abc import Sequence
from inspect import cleandoc

from mirascope import llm

from sto_chatbot.conversation.prompts.prompt_manipulation import (
    PreviousError,
    Prompt,
    format_prompt,
    pass_all_filter_func,
)
from sto_chatbot.conversation.prompts.prompt_template import PromptTemplate
from sto_chatbot.model.chat_history.chat_history import ChatHistory
from sto_chatbot.model.language import UserLanguage
from sto_chatbot.providers.providers import get_usual_structured_models
from sto_chatbot.providers.retry.retry_call import (
    ResponseProcessingSpec,
    generate_llm_call,
)

from .generic import parse_enum


def parse_user_language(response: llm.CallResponse) -> UserLanguage:
    return parse_enum(response, enum=UserLanguage, dict_key="language")


@generate_llm_call(
    response_processing=ResponseProcessingSpec(
        result_parser=parse_user_language, json_mode=True
    ),
    models=get_usual_structured_models(),
)
async def detect_language(
    chat_history: ChatHistory, *, errors: Sequence[PreviousError] | None = None
) -> Prompt:
    system_prompt = cleandoc(
        """
    You are a helpful polyglot assistant whose purpose is to help with language-related tasks. Your current goal is to determine in which language the user would most probably like to be addressed in. You will be provided with a history of messages containing the user's and previous answers from another assistant. In order to fulfill your task, follow the next steps:

    1. Assess whether the user has specifically requested being talked to in a given language or implied so with their wording. If so, answer with that one.
    2. If not, determine in which language the user is writing in, and answer with that one. Try to focus on their latest messages. Do not get confused about toponyms (names of places) since those are most likely in local languages that may not correspond to the user's.
    4. Answer with the full language name spelled in English, preferrably in full caps. Examples: "ENGLISH", "SPANISH", "CATALAN". If prompted to provide a JSON, use the language name as the value for the key "language".
    5. If you don't know the answer, or the language used is ambiguous to you, answer with "{unknown_lang}" as if it were a language of its own.
    """
    )

    return format_prompt(
        system_prompt_template=PromptTemplate(
            system_prompt, {"unknown_lang": UserLanguage.Unknown.value}
        ),
        chat_history=chat_history,
        message_filter_func=pass_all_filter_func,
        errors=errors,
    )
