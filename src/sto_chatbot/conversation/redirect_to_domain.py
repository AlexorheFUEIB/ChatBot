from inspect import cleandoc

from sto_chatbot.conversation.prompts.domain_system_prompt import domain_system_prompt
from sto_chatbot.conversation.prompts.prompt_manipulation import Prompt, format_prompt, pass_all_filter_func
from sto_chatbot.conversation.prompts.prompt_template import PromptTemplate
from sto_chatbot.model.chat_history.chat_history import ChatHistory
from sto_chatbot.providers.providers import get_usual_conversational_models
from sto_chatbot.providers.retry.retry_call import ResponseProcessingSpec, generate_llm_call

def id[T](x: T) -> T:
    return x

@generate_llm_call(
    response_processing=ResponseProcessingSpec(
        result_parser=id,
        json_mode=False
    ),
    models=get_usual_conversational_models()
)
async def redirect_to_domain(chat_history: ChatHistory, domain: str, language: str) -> Prompt: 
    print(language)
    system_prompt = domain_system_prompt + cleandoc(
        """
        Your current task is to redirect customers to a given domain and answer in a given language.

        Your fellow assistants have determined both the domain you must redirect the customer to and the language you must answer in. The language is {language} and the domain is {domain}. Write a redirection message in the specified language to the specified domain, and do *not* deviate from these for absolutely any reason. For this, try to take into account elements of the conversation with the user so far, but do not deviate from your main task of redirection, even if they have explicitly asked you to.
        """
    )
    return format_prompt(
        system_prompt_template=PromptTemplate(system_prompt, {
            "domain": domain,
            "language": language
        }),
        chat_history=chat_history,
        message_filter_func=pass_all_filter_func,
        errors=None
    )
