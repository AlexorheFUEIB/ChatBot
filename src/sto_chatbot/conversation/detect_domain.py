from collections.abc import Sequence
from enum import StrEnum
from inspect import cleandoc

from mirascope import llm

from sto_chatbot.conversation.generic import parse_enum
from sto_chatbot.conversation.prompts.domain_system_prompt import domain_system_prompt
from sto_chatbot.conversation.prompts.prompt_manipulation import (
    PreviousError,
    Prompt,
    format_prompt,
    pass_all_filter_func,
)
from sto_chatbot.conversation.prompts.prompt_template import PromptTemplate
from sto_chatbot.model.chat_history.chat_history import ChatHistory
from sto_chatbot.providers.providers import get_usual_structured_models
from sto_chatbot.providers.retry.retry_call import (
    ResponseProcessingSpec,
    generate_llm_call,
)


class Domain(StrEnum):
    Egatur = "EGATUR"
    Frontur = "FRONTUR"
    Biodiversity = "BIODIVERSITY"
    Energy = "ENERGY"
    Innovation = "INNOVATION"
    Unknown = "UNKNOWN"


def parse_domain(response: llm.CallResponse) -> Domain:
    return parse_enum(response, enum=Domain, dict_key="domain")


@generate_llm_call(
    response_processing=ResponseProcessingSpec(
        result_parser=parse_domain, json_mode=True
    ),
    models=get_usual_structured_models(),
)
async def detect_domain(
    chat_history: ChatHistory,
    domain_information: str,
    *,
    errors: Sequence[PreviousError] | None = None,
) -> Prompt:
    task_prompt = domain_system_prompt + cleandoc(
        """
        Your current task is to determine which of the possible domains is more likely to be of interest to the user given their messages. Use only the information provided below to answer. Do not explain what the domain is nor your reasoning. If prompted to provide a JSON, use the domain as the value for the key "domain".

        If the query given by the user is off-topic, choose "{domain_unknown_value}" as if it were a domain of its own.

        DOMAIN INFORMATION:
        {domain_information}
        """
    )
    fillers = {
        "domain_unknown_value": Domain.Unknown.value,
        "domain_information": domain_information,
    }

    return format_prompt(
        system_prompt_template=PromptTemplate(task_prompt, fillers),
        chat_history=chat_history,
        message_filter_func=pass_all_filter_func,
        errors=errors,
    )
